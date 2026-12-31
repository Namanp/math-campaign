import contextlib, importlib.util, io, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1]/'scripts/progress.py'
spec=importlib.util.spec_from_file_location('progress',P);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
class ProgressTests(unittest.TestCase):
 def test_empty_progress(self):
  cat,s=p.load();c=next(c for c in cat['courses'] if c['id']=='analysis')
  self.assertEqual(p.percent({'modules':{}},c),0)
 def test_full_progress(self):
  cat,s=p.load();c=next(c for c in cat['courses'] if c['id']=='algebra')
  state={'modules':{'algebra':{m['id']:{'level':4} for m in c['modules']}}}
  self.assertAlmostEqual(p.percent(state,c),100)
 def test_level_five_capped(self):
  cat,s=p.load();c=next(c for c in cat['courses'] if c['id']=='algebra')
  state={'modules':{'algebra':{m['id']:{'level':5} for m in c['modules']}}}
  self.assertAlmostEqual(p.percent(state,c),100)
 def test_status_distinguishes_provisional_and_independent(self):
  cat,_=p.load()
  state={'run_id':'test','modules':{'analysis':{'real':{'level':3},'metric':{'level':4,'review_stage':0}}},'course_clearances':{},'math55_capstone_passed':False}
  output=io.StringIO()
  with contextlib.redirect_stdout(output):
   p.status(cat,state)
  self.assertIn('includes provisional levels',output.getvalue())
  self.assertIn('Assessed modules: 2/',output.getvalue())
  self.assertIn('independently demonstrated (4/5): 1/',output.getvalue())
  self.assertIn('without a recorded review-stage advance: 1',output.getvalue())
if __name__=='__main__':unittest.main()
