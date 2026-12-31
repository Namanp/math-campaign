#!/usr/bin/env python3
"""Local Math Campaign save, recovery, and spaced review utility."""
import argparse
import copy
import datetime as dt
import fcntl
import hashlib
import json
import os
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / 'catalog.json'
STATE = ROOT / 'state/progress.json'
LOG = ROOT / 'state/assessment-log.jsonl'
BACKUPS = ROOT / 'state/checkpoints'
LOCK = ROOT / 'state/.lock'


class StateError(Exception):
    pass


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def atomic(path, data):
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        with temp.open('xb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        temp.unlink(missing_ok=True)


def date(value):
    try:
        if not isinstance(value, str) or len(value) != 10 or value[4] != '-' or value[7] != '-':
            raise ValueError
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        raise StateError('Review date must be YYYY-MM-DD')


def nonempty(value, label):
    if not isinstance(value, str) or not value.strip():
        raise StateError(label + ' must contain text')
    return value.strip()


def index(cat):
    if not isinstance(cat, dict) or cat.get('schema_version') != 1 or not isinstance(cat.get('courses'), list):
        raise StateError('Invalid catalog schema')
    courses = {}
    for course in cat['courses']:
        if not isinstance(course, dict):
            raise StateError('Invalid catalog course')
        cid = course.get('id')
        if not isinstance(cid, str) or cid in courses or not isinstance(course.get('title'), str) or course.get('tier') not in ('core', 'math55', 'honors', 'extension') or type(course.get('weight')) is not int or course['weight'] <= 0:
            raise StateError('Invalid or duplicate course')
        modules = course.get('modules')
        if not isinstance(modules, list) or not modules:
            raise StateError('Invalid modules for ' + cid)
        seen = set()
        for module in modules:
            if not isinstance(module, dict):
                raise StateError('Invalid catalog module in ' + cid)
            mid = module.get('id')
            if not isinstance(mid, str) or mid in seen or not isinstance(module.get('title'), str) or type(module.get('weight')) is not int or module['weight'] <= 0:
                raise StateError('Invalid or duplicate module in ' + cid)
            seen.add(mid)
        courses[cid] = course
    return courses


def level_of(state, course, module):
    return state['modules'].get(course, {}).get(module, {}).get('level', 0)


def validate(cat, state):
    courses = index(cat)
    if not isinstance(state, dict) or state.get('schema_version') != 1:
        raise StateError('Invalid progress schema')
    nonempty(state.get('run_id'), 'Run ID')
    if type(state.get('math55_capstone_passed')) is not bool:
        raise StateError('Invalid capstone flag')
    for key in ('created_at', 'last_updated_at'):
        nonempty(state.get(key), key)
    notes = state.get('placement_notes')
    if not isinstance(notes, dict) or any(k not in courses or not isinstance(v, str) for k, v in notes.items()):
        raise StateError('Invalid placement notes')
    modules = state.get('modules')
    if not isinstance(modules, dict):
        raise StateError('Invalid modules')
    for cid, records in modules.items():
        if cid not in courses or not isinstance(records, dict):
            raise StateError('Invalid course in progress: ' + cid)
        valid = {m['id'] for m in courses[cid]['modules']}
        for mid, record in records.items():
            if mid not in valid or not isinstance(record, dict):
                raise StateError('Invalid module: ' + cid + '/' + mid)
            value = record.get('level')
            if type(value) is not int or not 0 <= value <= 5:
                raise StateError('Invalid level: ' + cid + '/' + mid)
            if value >= 4:
                nonempty(record.get('evidence'), 'Mastery evidence')
            if value == 0 and record.get('review_date') is not None:
                raise StateError('Unassessed module has review date')
            if record.get('review_date') is not None:
                date(record['review_date'])
            stage = record.get('review_stage', 0)
            if type(stage) is not int or not 0 <= stage <= 3:
                raise StateError('Invalid review stage')
    clears = state.get('course_clearances')
    if not isinstance(clears, dict):
        raise StateError('Invalid clearances')
    for cid, record in clears.items():
        if cid not in courses or not isinstance(record, dict):
            raise StateError('Invalid clearance: ' + cid)
        nonempty(record.get('evidence'), 'Clearance evidence')
        nonempty(record.get('passed_at'), 'Clearance timestamp')
        if any(level_of(state, cid, m['id']) < 4 for m in courses[cid]['modules']):
            raise StateError('Clearance has unmastered modules: ' + cid)
    if state['math55_capstone_passed'] and any(c['id'] not in clears for c in courses.values() if c.get('tier') == 'math55'):
        raise StateError('Math 55 capstone has uncleared courses')


def journal(data):
    result = []
    for number, line in enumerate(data.decode().splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            raise StateError('Invalid journal line ' + str(number))
        if not isinstance(record, dict):
            raise StateError('Invalid journal line ' + str(number))
        result.append(record)
    return result


def load(allow_pending=False):
    cat = json.loads(CAT.read_text())
    transactions = [r for r in journal(LOG.read_bytes()) if 'state_after' in r]
    if transactions:
        last = transactions[-1]
        validate(cat, last['state_after'])
        if last.get('state_sha256') != sha(encode(last['state_after'])):
            raise StateError('Journal checksum mismatch')
    try:
        state = json.loads(STATE.read_text())
        validate(cat, state)
    except (json.JSONDecodeError, StateError):
        if not allow_pending or not transactions:
            raise
        state = None
    if transactions and (state is None or sha(encode(state)) != transactions[-1]['state_sha256']) and not allow_pending:
        raise StateError('Progress differs from journal; inspect and run recover --confirm')
    return cat, state


def checkpoint(state_data=None, log_data=None):
    state_data = STATE.read_bytes() if state_data is None else state_data
    log_data = LOG.read_bytes() if log_data is None else log_data
    name = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8]
    BACKUPS.mkdir(exist_ok=True)
    path = BACKUPS / name
    path.mkdir()
    atomic(path / 'progress.json', state_data)
    atomic(path / 'assessment-log.jsonl', log_data)
    atomic(path / 'manifest.json', encode({'state': sha(state_data), 'journal': sha(log_data)}))
    return path


def write_change(state, event):
    state['last_updated_at'] = now()
    validate(json.loads(CAT.read_text()), state)
    old_state, old_log = STATE.read_bytes(), LOG.read_bytes()
    backup = checkpoint(old_state, old_log)
    data = encode(state)
    record = {'timestamp': now(), **event, 'state_sha256': sha(data), 'state_after': state}
    # Journal is a write-ahead record. Recovery completes an interrupted state write.
    atomic(LOG, old_log + json.dumps(record, ensure_ascii=False, sort_keys=True).encode() + b'\n')
    atomic(STATE, data)
    print('Safety checkpoint:', backup.relative_to(ROOT))


def percent(state, course):
    weight = sum(m['weight'] for m in course['modules'])
    return 100 * sum(m['weight'] * min(4, level_of(state, course['id'], m['id'])) / 4 for m in course['modules']) / weight


def due_reviews(cat, state, all_dates=False):
    rows = []
    for course in cat['courses']:
        for module in course['modules']:
            record = state['modules'].get(course['id'], {}).get(module['id'], {})
            when = record.get('review_date')
            if record.get('level', 0) >= 4 and when and (all_dates or date(when) <= today()):
                rows.append((when, course['id'], module['id'], record['level']))
    return sorted(rows)


def status(cat, state):
    included = [c for c in cat['courses'] if c['tier'] != 'extension']
    total = sum(c['weight'] for c in included)
    score = sum(c['weight'] * percent(state, c) / 100 for c in included)
    print('Math Campaign |', state['run_id'])
    print('Mission: original mathematical contribution (curriculum is an early milestone)')
    print(f'Honors curriculum proficiency estimate: {score/total*100:.1f}% (includes provisional levels; not credits)')
    assessed = sum(level_of(state, c['id'], m['id']) > 0 for c in included for m in c['modules'])
    independent = sum(level_of(state, c['id'], m['id']) >= 4 for c in included for m in c['modules'])
    modules = sum(len(c['modules']) for c in included)
    pending = sum(
        level_of(state, c['id'], m['id']) >= 4
        and state['modules'][c['id']][m['id']].get('review_stage', 0) == 0
        for c in included for m in c['modules']
    )
    print(f'Assessed modules: {assessed}/{modules}; independently demonstrated (4/5): {independent}/{modules}')
    print(f'Independent modules without a recorded review-stage advance: {pending} (confirm delayed evidence in journal)')
    for c in cat['courses']:
        value = percent(state, c)
        filled = min(20, round(value / 5))
        cleared = ' ✓ CLEARED' if c['id'] in state['course_clearances'] else ''
        print(f"[{'█'*filled}{'░'*(20-filled)}] {value:5.1f}%  {c['id']:<16} {c['title']}{cleared}")
    core = [c for c in cat['courses'] if c['tier'] == 'math55']
    passed = all(c['id'] in state['course_clearances'] for c in core) and state['math55_capstone_passed']
    print('Math 55-equivalent benchmark:', 'CLEARED' if passed else 'NOT CLEARED')
    print('Due mastered-module reviews:', len(due_reviews(cat, state)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('status')
    show = sub.add_parser('show'); show.add_argument('course')
    review = sub.add_parser('review'); review.add_argument('--all', action='store_true')
    sub.add_parser('checkpoint')
    recover = sub.add_parser('recover'); recover.add_argument('--confirm', action='store_true')
    restore = sub.add_parser('restore'); restore.add_argument('checkpoint'); restore.add_argument('--confirm', action='store_true')
    change = sub.add_parser('set'); change.add_argument('course'); change.add_argument('module'); change.add_argument('level', type=int)
    change.add_argument('--note', required=True); change.add_argument('--source', required=True, choices=['diagnostic', 'oral', 'written', 'review', 'import'])
    change.add_argument('--evidence'); change.add_argument('--review-date')
    clear = sub.add_parser('clear'); clear.add_argument('course'); clear.add_argument('--evidence', required=True)
    core = sub.add_parser('math55-clear'); core.add_argument('--evidence', required=True)
    new = sub.add_parser('new-run'); new.add_argument('--confirm', action='store_true'); new.add_argument('--name')
    args = p.parse_args()
    with LOCK.open('a+b') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        cat, state = load(allow_pending=args.cmd == 'recover')
        courses = index(cat)
        if args.cmd == 'recover':
            transactions = [r for r in journal(LOG.read_bytes()) if 'state_after' in r]
            if not transactions or (state is not None and sha(encode(state)) == transactions[-1]['state_sha256']):
                print('Progress already matches journal'); return
            if not args.confirm:
                raise StateError('Recovery will replace progress from journal; rerun with --confirm')
            backup = checkpoint()
            atomic(STATE, encode(transactions[-1]['state_after']))
            print('Recovered progress; previous files at', backup.relative_to(ROOT)); return
        if args.cmd == 'status': status(cat, state); return
        if args.cmd == 'show':
            if args.course not in courses: raise StateError('Unknown course')
            course = courses[args.course]
            print(course['title'], f'— {percent(state, course):.1f}%')
            for module in course['modules']:
                record = state['modules'].get(args.course, {}).get(module['id'], {})
                print(f" {module['id']:<18} {record.get('level', 0)}/5  {module['title']}  review: {record.get('review_date') or '—'}")
            return
        if args.cmd == 'review':
            rows = due_reviews(cat, state, args.all)
            if not rows: print('No due mastered-module reviews')
            for when, cid, mid, level in rows: print(f'{when}  {cid}/{mid}  {level}/5')
            return
        if args.cmd == 'checkpoint':
            print('Checkpoint saved:', checkpoint().relative_to(ROOT)); return
        if args.cmd == 'restore':
            path = BACKUPS / args.checkpoint
            if path.name != args.checkpoint or not path.is_dir() or path.is_symlink():
                raise StateError('Unknown checkpoint')
            manifest = json.loads((path / 'manifest.json').read_text())
            saved_state = (path / 'progress.json').read_bytes()
            saved_log = (path / 'assessment-log.jsonl').read_bytes()
            if sha(saved_state) != manifest.get('state') or sha(saved_log) != manifest.get('journal'):
                raise StateError('Checkpoint checksum mismatch')
            restored = json.loads(saved_state)
            validate(cat, restored)
            journal(saved_log)
            print(f"Checkpoint {args.checkpoint}: run {restored['run_id']}, {sum(map(len, restored['modules'].values()))} assessed modules")
            if not args.confirm: raise StateError('Restore will replace progress; rerun with --confirm')
            write_change(restored, {'event': 'restore', 'run_id': restored['run_id'], 'checkpoint': args.checkpoint})
            print('Restored local progress'); return
        if args.cmd == 'new-run':
            if not args.confirm: raise StateError('New run requires --confirm')
            old = state['run_id']
            new_id = nonempty(args.name or 'run-' + uuid.uuid4().hex[:8], 'Run ID')
            if new_id == old: raise StateError('New run ID must differ')
            state.update(run_id=new_id, created_at=now(), modules={}, course_clearances={}, math55_capstone_passed=False, placement_notes={})
            write_change(state, {'event': 'new-run', 'previous_run': old, 'run_id': new_id})
            print('Created new run', new_id); return
        if args.cmd == 'set':
            if args.course not in courses: raise StateError('Unknown course')
            if args.module not in {m['id'] for m in courses[args.course]['modules']}: raise StateError('Unknown module')
            if not 0 <= args.level <= 5: raise StateError('Level must be 0..5')
            if args.source == 'diagnostic' and args.level >= 4:
                raise StateError('Diagnostic placement is provisional and cannot award level 4/5')
            note = nonempty(args.note, 'Note')
            evidence = nonempty(args.evidence, 'Evidence') if args.level >= 4 else (args.evidence or '').strip()
            if args.review_date: date(args.review_date)
            if args.level == 0 and args.review_date: raise StateError('Unassessed modules cannot have a review date')
            old_record = state['modules'].get(args.course, {}).get(args.module, {})
            old_level = old_record.get('level', 0)
            stage = min(3, old_record.get('review_stage', 0) + 1) if args.source == 'review' and args.level >= 4 and old_level >= 4 else 0
            interval = (1, 7, 30, 30)[stage]
            review_date = args.review_date or ((today() + dt.timedelta(days=interval)).isoformat() if args.level >= 4 else None)
            state['modules'].setdefault(args.course, {})[args.module] = {
                'level': args.level, 'source': args.source, 'note': note, 'evidence': evidence,
                'review_date': review_date, 'review_stage': stage, 'updated_at': now()}
            revoked = state['course_clearances'].pop(args.course, None) if args.level < 4 else None
            if revoked and courses[args.course]['tier'] == 'math55':
                state['math55_capstone_passed'] = False
            write_change(state, {'event': 'set', 'run_id': state['run_id'], 'course': args.course, 'module': args.module,
                                 'old_level': old_level, 'level': args.level, 'source': args.source, 'note': note,
                                 'evidence': evidence, 'review_date': review_date, 'revoked_clearance': revoked})
            print(f'Updated {args.course}/{args.module}: {old_level} → {args.level}/5; review {review_date or "unscheduled"}'); return
        if args.cmd == 'clear':
            if args.course not in courses: raise StateError('Unknown course')
            evidence = nonempty(args.evidence, 'Capstone evidence')
            pending = [m['id'] for m in courses[args.course]['modules'] if level_of(state, args.course, m['id']) < 4]
            if pending: raise StateError('Modules below 4: ' + ', '.join(pending))
            previous = copy.deepcopy(state['course_clearances'].get(args.course))
            state['course_clearances'][args.course] = {'passed_at': now(), 'evidence': evidence}
            write_change(state, {'event': 'course-clear', 'run_id': state['run_id'], 'course': args.course,
                                 'previous_clearance': previous, 'evidence': evidence})
            print('Course cleared:', args.course); return
        if args.cmd == 'math55-clear':
            evidence = nonempty(args.evidence, 'Capstone evidence')
            missing = [c['id'] for c in cat['courses'] if c['tier'] == 'math55' and c['id'] not in state['course_clearances']]
            if missing: raise StateError('Uncleared Math 55 courses: ' + ', '.join(missing))
            state['math55_capstone_passed'] = True
            write_change(state, {'event': 'math55-clear', 'run_id': state['run_id'], 'evidence': evidence})
            print('Math 55-equivalent capstone cleared')


if __name__ == '__main__':
    try:
        main()
    except (StateError, OSError, ValueError, KeyError, UnicodeError) as exc:
        print('Error:', exc, file=sys.stderr)
        sys.exit(2)
