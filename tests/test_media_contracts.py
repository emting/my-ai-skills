import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_media_contracts import validate,release_ready
from jsonschema import ValidationError

def shot():return {'shot_id':'s1','start_ms':0,'end_ms':1000,'voice_ref':None,'visual_asset_ids':['a1'],'caption':'demo','camera':'fixed','transition':'cut','review_status':'draft'}
def check(status='pass',evidence='fixture'):
    return {'file':'test.mp4','check':'duration','expected':1000,'actual':1000,'status':status,'evidence':evidence,'required':True}
class Tests(unittest.TestCase):
    def test_storyboard_normal(self):self.assertTrue(validate('storyboard',{'duration_ms':1000,'timing':'estimated','shots':[shot()]}))
    def test_storyboard_overlap(self):
        b=shot();b.update(shot_id='s2',start_ms=900,end_ms=2000)
        with self.assertRaises(ValueError):validate('storyboard',{'duration_ms':2000,'timing':'estimated','shots':[shot(),b]})
    def test_storyboard_missing(self):
        with self.assertRaises(ValidationError):validate('storyboard',{'duration_ms':1000,'shots':[shot()]})
    def test_storyboard_bad_duration(self):
        with self.assertRaises(ValueError):validate('storyboard',{'duration_ms':2000,'timing':'measured','shots':[shot()]})
    def test_qa_pass(self):self.assertTrue(validate('qa',{'checks':[check()]}));self.assertTrue(release_ready([check()]))
    def test_unknown_blocks(self):self.assertFalse(release_ready([check('unknown','')]))
    def test_fail_blocks(self):self.assertFalse(release_ready([check('fail')]))
    def test_no_evidence(self):
        with self.assertRaises(ValueError):validate('qa',{'checks':[check('pass','')]})
    def test_empty_check_block(self):self.assertFalse(release_ready([]))
    def test_handoff_blockers(self):self.assertTrue(validate('handoff',{'project_id':'demo','run_id':'r1','skill_version':'0.1.0','input_refs':[],'outputs':[],'checks':[],'blockers':['source unavailable']}))
    def test_asset_duplicates(self):
        a={'asset_id':'a1','role':'sprite','path':'demo.png','dimensions':{'width':32,'height':32},'format':'png','alpha':True,'source':'fixture','license':'original','model':None,'version':'1','status':'draft'}
        with self.assertRaises(ValueError):validate('assets',{'assets':[a,a]})
    def test_registry_package_match(self):
        entries = json.loads((ROOT / 'skills.json').read_text(encoding='utf-8'))['skills']
        candidates = [entry for entry in entries if {'candidate', 'media'} <= set(entry.get('tags', []))]
        self.assertEqual(len(candidates), 11)
        for x in candidates:
            m=json.loads((ROOT/x['manifest']).read_text());s=(ROOT/x['instruction_file']).read_text()
            for k in ('id','name','description','runtime','risk_level'):self.assertEqual(x[k],m[k])
            expected_version = '0.2.0' if x['id'] in {'video-analyzer', 'podcast-clipper', 'media-qa'} else '0.1.0'
            self.assertEqual(m['version'], expected_version)
            self.assertEqual(m['runtime'], 'instruction_only')
            self.assertEqual(m['activation_policy'], 'explicit_request')
            self.assertEqual(m['source']['status'], 'candidate_unverified')
            self.assertNotIn('recommendation', x)
            self.assertTrue(s.startswith('---\nname: '+x['id']+'\n'))
            self.assertEqual(s.count('\n# '),1)
            self.assertTrue(m['safety']['requires_user_confirmation']);self.assertFalse(m['permissions']['network'])
            for h in ('觸發與輸入','標準執行契約','輸出契約','安全與人工核准','停止條件','關聯技能','來源追蹤'):self.assertIn('## '+h,s)
if __name__=='__main__':unittest.main()
