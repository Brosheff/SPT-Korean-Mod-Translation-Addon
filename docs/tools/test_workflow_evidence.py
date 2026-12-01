"""Positive controls and deliberate failures; writes only temporary fixtures."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_workflow as workflow
import workflow_evidence as evidence


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'original'
        self.source.mkdir()
        self.write('original/en.json', {'q acceptPlayerMessage':'Bring {0}.', 'gun Name':'AK-74M (FMJ)'})
        self.write('original/quests.json', {'q':{'_id':'q', 'traderId':'trader', 'acceptPlayerMessage':'q acceptPlayerMessage'}})
        self.inv = evidence.inventory(self.source)
        self.write('record.md', 'Reviewed actual source, scope, speaker and meaning. Keep model names. Internal identifiers are not displayed.')
        self.proof = self.ref('record.md', 'Reviewed actual source')
        self.row = {'key':'q acceptPlayerMessage','source':'Bring {0}.','translation':'{0}을 가져오겠습니다.', 'match_mode':'exact','display_type':'default'}
        self.gun = {'key':'gun Name','source':'AK-74M (FMJ)','translation':'AK-74M (FMJ)', 'match_mode':'item_decorated','display_type':'item_name'}
        self.profile = {'schema_version':1,'target_spt':'4.1.6','mod_id':'example','mod_name':'Example','mod_version':'1.0', 'channels':{'locale':[self.row,self.gun]}}
        self.write('translations/example.json', self.profile)
        self.write('src/Hooks.cs', 'class Hooks { void Install() { Draw(); Load(); } void Draw() {} void Load() {} }')
        self.manifest = {'schema_version':2,'source_digest':self.inv['source_digest'],'round':1,'previous':None,
                         'targets':[], 'file_reviews':{}, 'stages':{}, 'outcomes':{}, 'documents':{}, 'changes':{}}
        self.candidate = next(c for c in self.inv['candidates'] if c['key'] == self.row['key'])
        for c in self.inv['candidates']:
            t = {'id':c['id'],'status':'non_target','reason':'Original definition uses this as an internal ID',
                 'rule':self.ref('record.md','Internal identifiers are not displayed.'),
                 'decision_review':self.review(evidence.subject_hash(c))}
            if c['file'] == 'en.json':
                is_gun = c['key'] == 'gun Name'
                row = self.gun if is_gun else self.row
                t.update(status='source_kept' if is_gun else 'translated',kind='locale',key=c['key'],
                         evidence={**self.ref('translations/example.json'), 'pointer':'/channels/locale/' + ('1' if is_gun else '0')})
                sh = evidence.subject_hash(c, row['translation'])
                t['classification'] = {'display_type':row['display_type'],'match_mode':row['match_mode'],'review':self.review(sh)}
                t['meaning_review'] = self.review(sh)
                t['route'] = {'profile_id':'example','channel':'locale','status':'static_reviewed','review':self.review(sh),
                              'output':{**self.ref('src/Hooks.cs','Draw();'),'symbol':'Draw'},
                              'registration':{**self.ref('src/Hooks.cs','Install()'),'symbol':'Install'},
                              'loader':{**self.ref('src/Hooks.cs','Load();'),'symbol':'Load'}}
                if not is_gun:
                    t['speaker'] = {'role':'player','field':'acceptPlayerMessage','trader_id':'trader','review':self.review(sh)}
                else:
                    t['reason'] = 'Confirmed model name remains unchanged'
                    t['rule'] = self.ref('record.md','Keep model names.')
            self.manifest['targets'].append(t)
        for file, info in self.inv['files'].items():
            self.manifest['file_reviews'][file] = self.review(info['sha256'])
        for stage in evidence.STAGES:
            self.manifest['stages'][stage] = {'status':'passed','evidence':[self.proof]}
        for stage in ('build','package','game'):
            self.manifest['outcomes'][stage] = {'status':'not_run','reason':'Synthetic fixture only'}
        for rel in ('docs/AGENTS.md','docs/모드번역_작업절차.md','docs/응답전_필수확인.md',
                    'docs/번역작업안내서.md','docs/TRANSLATION_FORMAT.md','docs/prompts/translate_prompt.txt'):
            self.write(rel,'Synthetic document fixture')
            self.manifest['documents'][rel] = self.ref(rel)['sha256']
        self.write('baseline.json', evidence.protected_files(self.root))
        self.manifest['baseline'] = self.ref('baseline.json')
        self.write('versions.csv','filename,profile_id,version,basis,archive,evidence_type,checked_on\nexample.json,example,1.0,fixture original,original.zip,source,2026-10-29\n')
        self.write('ledger.md','| example.json | 1.0 | original.zip | fixture |')
        self.manifest['versions'] = {'csv':self.ref('versions.csv'),'ledger':self.ref('ledger.md'),'review':self.review(self.inv['source_digest'])}
        self.target = next(t for t in self.manifest['targets'] if t['id'] == self.candidate['id'])

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(value,ensure_ascii=False,indent=2) if not isinstance(value,str) else value,encoding='utf-8')

    def ref(self,name,excerpt=None):
        result = {'file':name,'sha256':evidence.digest((self.root/name).read_bytes())}
        if excerpt is not None:
            result['excerpt'] = excerpt
        return result

    def review(self,subject):
        return {'status':'reviewed','subject_sha256':subject,'evidence':self.proof}

    def run_check(self, complete=True, inventory=True):
        self.write('manifest.json',self.manifest)
        self.write('inventory.json',self.inv)
        return workflow.handoff_checks(self.root,self.root/'manifest.json',self.root/'inventory.json' if inventory else None,
                                       complete,self.source)

    def fails(self, fragment):
        errors = self.run_check()
        self.assertTrue(any(fragment in e for e in errors), errors)

    def refresh_profile(self):
        self.write('translations/example.json',self.profile)
        for t in self.manifest['targets']:
            if t.get('evidence',{}).get('file') == 'translations/example.json':
                t['evidence']['sha256'] = self.ref('translations/example.json')['sha256']
        # Review refreshed only for tests deliberately isolating a later check.
        for t in self.manifest['targets']:
            if t.get('kind') == 'locale':
                c = next(c for c in self.inv['candidates'] if c['id'] == t['id'])
                row = self.profile['channels']['locale'][int(t['evidence']['pointer'].split('/')[-1])]
                sh = evidence.subject_hash(c,row['translation'])
                t['meaning_review']=self.review(sh)
                t['classification']['review']=self.review(sh)
                t['route']['review']=self.review(sh)
                if 'speaker' in t: t['speaker']['review']=self.review(sh)
        baseline = evidence.read_json(self.root/'baseline.json')
        current = evidence.protected_files(self.root)
        self.manifest['changes']={k:{'before':baseline.get(k),'after':current.get(k),'evidence':self.proof}
                                  for k in set(baseline)|set(current) if baseline.get(k)!=current.get(k)}

    def test_valid_complete_static_only(self):
        self.assertEqual([],self.run_check())

    def test_inventory_removed_candidate(self):
        self.inv['candidates'].pop()
        self.fails('independent extraction')

    def test_record_removed_candidate(self):
        self.manifest['targets'].pop()
        self.fails('candidate/target set')

    def test_candidate_removed_from_both(self):
        ident=self.inv['candidates'].pop()['id']
        self.manifest['targets']=[t for t in self.manifest['targets'] if t['id']!=ident]
        self.fails('independent extraction')

    def test_no_inventory(self):
        self.assertIn('inventory and --original required',str(self.run_check(inventory=False)))

    def test_legacy_complete_without_inventory(self):
        self.manifest={'schema_version':1,'targets':[{'id':'x','status':'source_kept','reason':'not done'}]}
        self.fails('schema_version 2')

    def test_unjustified_source_kept(self):
        self.target['status']='source_kept'
        self.target.pop('decision_review')
        self.fails('review incomplete')

    def test_missing_speaker(self):
        self.target.pop('speaker')
        self.fails('speaker differs')

    def test_player_as_trader(self):
        self.target['speaker']['role']='issuer'
        self.fails('speaker differs')

    def test_wrong_source(self):
        self.row['source']='Different English'
        self.refresh_profile()
        self.fails('original source mismatch')

    def test_match_mode_transition_removed(self):
        self.gun.pop('match_mode')
        self.refresh_profile()
        self.fails('inheritance mismatch')

    def test_wrong_display_type(self):
        self.row['display_type']='quest_title'
        self.refresh_profile()
        self.fails('display_type mismatch')

    def test_wrong_classification_also_changed(self):
        self.row['display_type']='quest_title'
        self.target['classification']['display_type']='quest_title'
        self.refresh_profile()
        self.fails('original quest definition')

    def test_placeholder_removed(self):
        self.row['translation']='가져오겠습니다.'
        self.refresh_profile()
        self.fails('variable/tag mismatch')

    def test_unsupported_channel(self):
        self.target['route']['channel']='new_ui'
        self.fails('profile/channel mismatch')

    def test_comment_only_registration(self):
        self.write('src/Hooks.cs','class Hooks { /* Install() */ void Draw() {} void Load() {} }')
        self.target['route']['registration']=dict(self.ref('src/Hooks.cs','Install()'),symbol='Install')
        self.target['route']['output']=dict(self.ref('src/Hooks.cs','Draw()'),symbol='Draw')
        self.fails('only in comments')

    def test_version_csv_mismatch(self):
        self.write('versions.csv','filename,profile_id,version,basis,archive\nexample.json,example,9.0,fixture,original.zip\n')
        self.manifest['versions']['csv']=self.ref('versions.csv')
        self.fails('mod_version differs')

    def test_version_ledger_mismatch(self):
        self.write('ledger.md','| example.json | 9.0 | original.zip | fixture |')
        self.manifest['versions']['ledger']=self.ref('ledger.md')
        self.fails('ledger mismatch')

    def test_existing_translation_changed(self):
        self.row['translation']='임의 변경'
        self.write('translations/example.json',self.profile)
        self.fails('regression change list mismatch')

    def test_stage_missing(self):
        self.manifest['stages'].pop('survey')
        self.fails('eleven workflow stages')

    def test_prior_stage_incomplete(self):
        self.manifest['stages']['survey']={'status':'pending','reason':'not read'}
        self.fails('predecessor stage incomplete')

    def test_blocked(self):
        self.target.update(status='blocked',reason='unconnected UI')
        self.fails('blocked target')

    def test_previous_pending_disappears(self):
        previous=copy.deepcopy(self.manifest)
        previous['targets'].append({'id':'removed-key','status':'blocked','reason':'not translated'})
        self.write('previous.json',previous)
        self.manifest.update(round=2,previous=self.ref('previous.json'))
        self.fails('previous targets disappeared')

    def test_missing_previous(self):
        self.manifest['round']=2
        self.fails('hashed evidence object required')

    def test_documented_rescope_preserves_old_state(self):
        old={'id':'removed-key','status':'blocked','reason':'Old source removed this key'}
        previous=copy.deepcopy(self.manifest)
        previous['targets'].append(old)
        self.write('previous.json',previous)
        self.manifest.update(round=2,previous=self.ref('previous.json'),
                             retired={'removed-key':{'previous_target':old,'reason':'Reviewed original version change','evidence':self.proof}})
        self.assertEqual([],self.run_check())

    def test_source_file_added(self):
        self.write('original/new.json',{'label':'Missing label'})
        self.fails('independent extraction')

    def test_unreviewed_binary(self):
        (self.source/'ui.dll').write_bytes(b'MZfixture')
        fresh=evidence.inventory(self.source)
        self.inv=fresh
        self.manifest['source_digest']=fresh['source_digest']
        self.fails('file review coverage')

    def test_valid_variant(self):
        self.row['source']='Fetch {0}.'
        self.row['source_variants']=['Bring {0}.']
        self.target['variant_review']={**self.review(evidence.subject_hash(self.candidate,self.row['translation'])),'origin':'server_snapshot'}
        self.refresh_profile()
        self.assertEqual([],self.run_check())

    def test_variant_without_runtime_evidence(self):
        self.row['source_variants']=['Fetch {0}.']
        self.refresh_profile()
        self.fails('review incomplete')

    def test_native_locale(self):
        # Existing native JSON uses scalar strings; original supplies source.
        self.write('native-locales/pitfireteam/krx.json',{'q acceptPlayerMessage':'{0}을 가져오겠습니다.'})
        self.target.update(kind='native_locale',evidence={**self.ref('native-locales/pitfireteam/krx.json'),'pointer':'/q acceptPlayerMessage'})
        self.target['route'].update(profile_id='pitfireteam',channel='native_locale')
        self.write('src/Native.cs','void Load() { Read("pitfireteam", "native_locale"); }')
        self.target['route']['loader']={**self.ref('src/Native.cs','Read("pitfireteam", "native_locale");'),'symbol':'Read'}
        self.refresh_profile()
        self.assertEqual([],self.run_check())

    def test_f12_empty_keys(self):
        self.target.pop('speaker')
        self.candidate.pop('quest_facts')
        # Exercise row validation independently with a real code-derived candidate.
        self.write('config-ui/example.json',{'plugin_guid':'example','mod_version':'1.0','entries':[
            {'section':'','key':'','source_display_name':'Bring {0}.','translation_display_name':'{0} 가져오기'}]})
        self.target.update(kind='f12',section='',key='',evidence={**self.ref('config-ui/example.json'),
            'pointer':'/entries/0','source_field':'source_display_name','translation_field':'translation_display_name'})
        sh=evidence.subject_hash(self.candidate,'{0} 가져오기')
        self.target['classification']['review']=self.review(sh)
        self.target['meaning_review']=self.review(sh)
        self.target['route'].update(channel='f12',review=self.review(sh))
        evidence.selected_row(self.root,self.target,self.candidate)

    def test_csharp_comments_not_candidates(self):
        values=list(evidence.code_literals('// "not UI"\n var x = "UI"; /* "also not" */ var y = @"A ""B""";'))
        self.assertEqual([v[1] for v in values],['UI','A "B"'])

    def test_dynamic_literal_remains_review_candidate(self):
        values=list(evidence.code_literals('var x = $"Count {n}";'))
        self.assertEqual(values[0][2],'dynamic_literal')

    def test_malformed_json_not_silently_omitted(self):
        self.write('original/broken.json','{"a":"x","a":"y"}')
        fresh=evidence.inventory(self.source)
        self.assertEqual(fresh['files']['broken.json']['mode'],'unparsed')

    def test_path_escape(self):
        with self.assertRaises(ValueError):
            evidence.local_file(self.root,'../outside')

    def test_original_unchanged_without_translation_row(self):
        t=next(t for t in self.manifest['targets'] if t.get('key')=='gun Name')
        c=next(c for c in self.inv['candidates'] if c['id']==t['id'])
        t.pop('evidence')
        t['original_unchanged']=True
        t['route']['review']=self.review(evidence.subject_hash(c))
        t['meaning_review']=self.review(evidence.subject_hash(c))
        self.assertEqual([],self.run_check())

    def test_prepare_is_pending_not_complete(self):
        self.manifest=evidence.prepare_manifest(self.root,self.inv,'baseline.json')
        self.assertEqual([],self.run_check(complete=False))
        self.fails('blocked target')

    def test_stale_document(self):
        self.write('docs/AGENTS.md','changed rules')
        self.fails('stale evidence hash')

    def test_disabled_row(self):
        self.row['enabled']=False
        self.refresh_profile()
        self.fails('disabled translation')

    def test_embedded_manual_english(self):
        self.row['translation']='{0}을 가져오겠습니다.\n(Bring {0}.)'
        self.row['display_type']='quest_title'
        self.refresh_profile()
        self.fails('display policy violation')

    def test_missing_version_date(self):
        self.write('versions.csv','filename,profile_id,version,basis,archive\nexample.json,example,1.0,fixture,original.zip\n')
        self.manifest['versions']['csv']=self.ref('versions.csv')
        self.fails('evidence type/date missing')

    def test_known_game_failure_blocks_complete(self):
        self.manifest['outcomes']['game']={'status':'failed','evidence':self.proof}
        self.fails('known failed outcome')

    def test_corrupt_inventory_shape(self):
        self.inv=[]
        self.fails('inventory and --original required')

    def test_runtime_audit_inherited_mode_and_missing_key(self):
        from audit_runtime_coverage import audit_maps
        doc={'channels':{'locale':[{'key':'a','source':'Alpha','translation':'알파','match_mode':'exact'},
                                   {'key':'b','source':'Beta','translation':'베타'}]}}
        result=audit_maps({'a':' Alpha ', 'b':'Beta'}, {'a':'Alpha','b':'Beta','c':'New text'}, {}, [('test',doc)])
        self.assertEqual(result['summary']['text_matches_only'],2)
        self.assertEqual(result['uncovered'][0]['key'],'c')
        self.assertEqual(result['uncovered'][0]['reason'],'missing_in_korean_snapshot_review_supplier')

    def test_runtime_audit_bad_mode_not_matching(self):
        from audit_runtime_coverage import audit_maps
        doc={'channels':{'locale':[{'key':'a','source':'Alpha','translation':'알파'}]}}
        result=audit_maps({'a':'Alpha'}, {'a':'Alpha'}, {}, [('test',doc)])
        self.assertEqual(result['summary']['text_matches_only'],0)

    def test_runtime_audit_disabled_profile_not_coverage(self):
        from audit_runtime_coverage import audit_maps
        doc={'enabled':False,'channels':{'locale':[{'key':'a','source':'Alpha','translation':'알파','match_mode':'exact'}]}}
        result=audit_maps({'a':'Alpha'}, {'a':'Alpha'}, {}, [('test',doc)])
        self.assertEqual(result['uncovered'][0]['key'],'a')

    def test_no_inventory_empty_manifest(self):
        self.manifest=[]
        self.fails('must be an object')


if __name__ == '__main__':
    unittest.main(verbosity=2)
