"""R003 FreePlace-only source/profile/hook static regression. Not a Unity runtime test."""
import copy
import hashlib
import json
import re
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REF=ROOT/'docs/reference-data/HideoutPosters-0.5.22/R003/HideoutPostersClient.cs'
P=ROOT/'translations/Hideout Posters.json'
HOOK=ROOT/'src/HideoutPostersUiHooks.cs'
PLUGIN=ROOT/'src/Plugin.cs'
R001=ROOT/'docs/records/work-history/HideoutPosters-0.5.22/R001/R001-translations-15.json'
KINDS={'exact':111,'segment':85,'template':19,'regex_segment':1}
BRIDGE=['Txt','UpdateHud','Select','RefreshGrid','DoReload','DrawPicker','OnGUI']
FIELDS=['hudText','hudShadow','infoTx','pvInfo','pvSize','favTx','plTxt','folderTx','sortTx','countTx']

def problems(p,h,plugin,s):
    errors=[]
    def chk(ok,msg):
        if not ok:errors.append(msg)
    rows_all=p.get('channels',{}).get('small_ui',[])
    rows=rows_all[:216]
    # Lock the previous R003 scope while allowing R004's separately audited
    # Range Day entries to follow it. A prefix-only count is not protection.
    canonical=json.dumps(rows, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    # R005 corrected R003's broad " unlocked" segment that corrupted the
    # separate raid collection message "(already unlocked)". Guard the original
    # 215 entries and verify that precisely one documented row changed.
    original=json.loads((ROOT/"docs/records/work-history/HideoutPosters-0.5.22/R005/R005-previous-r003-rules.json").read_text(encoding='utf8'))
    chk(hashlib.sha256(json.dumps(original,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()=='b91685e716fb3b612a5b8fc0f8974762a885ad50a2e9be7805f26769ea3fc568','original R003 semantic baseline')
    chk(all(rows[i]==original[i] for i in range(216) if i!=140),'other 215 R003 rules unchanged')
    chk(rows[140]=={'id':'hideout.posters.ui.141','source':r' / (?<total>[0-9]+) unlocked','translation':' / {total}개 해금','match_mode':'regex_segment'},'R005 guarded collection counter')

    chk(len(rows_all)>=216,'R003 preserved as prefix')
    chk((p.get('mod_id'),p.get('mod_version'))==('praedlab.hideoutposters','0.5.22'),'mod/version')
    chk(len(rows)==216,'216 R003 UI rules')
    chk(len({r.get('id') for r in rows})==len(rows),'unique IDs')
    chk(len({r.get('source') for r in rows})==len(rows),'unique sources')
    chk({m:sum(r.get('match_mode')==m for r in rows) for m in KINDS}==KINDS,'rule kinds')
    chk(all(r.get('translation') and r.get('source') and r.get('match_mode') in KINDS for r in rows),'valid UI rules')
    chk(not any(r.get('source') in ('{name}','{file}','<filename>','Name','Text','Measure') for r in rows),'no filename/input rewriting')
    expected=set(('HIDEOUT POSTERS','Search...','FOLDER: ALL','PLACEMENT KEYS','hang','No favorite yet: click ☆ on a poster','placement cancelled','a poster is already here: take it down first','poster hung: {name} ({count} free poster(s))','{count} poster(s) repaired ({holes} hole(s) removed)','light color: WARM WHITE','fixings: WASHI TAPE','corner: BOTTOM LEFT','light: RAINBOW NEON','LANDSCAPE   ·','PORTRAIT   ·','SQUARE   ·'))
    chk(expected <= {r.get('source') for r in rows},'required source UI families')
    chk(p.get('channels',{}).get('locale') == json.loads(R001.read_text(encoding='utf-8'))['rows'],'R001 locale preserved')
    chk('internal const string Ver = "0.5.22"' in s,'source version')
    for m in BRIDGE:
        chk(re.search(r'\b(?:void|TextMeshProUGUI)\s+' + re.escape(m)+r'\(',s)!=None,f'source FreePlace.{m}')
    for f in FIELDS:chk(re.search(r'\b'+f+r'\b',s)!=None,'source field '+f)
    chk('namespace PraEDLab.HideoutPosters' in s and 'class FreePlace' in s,'source owner')
    chk('OwnerType = "PraEDLab.HideoutPosters.FreePlace"' in h,'version-bound owner')
    chk('PluginType = "PraEDLab.HideoutPosters.PostersPlugin"' in h and '"0.5.22"' in h,'version guard')
    chk('GetRawConstantValue()' in h and 'GetMethod("Txt"' in h,'exact source contract')
    chk('GetMethod(name, flags' in h and 'if (m == null' in h,'all-method atomic precheck')
    chk(all(f'"{m}"' in h for m in BRIDGE[1:]),'all callback hooks')
    chk('if (__0 == "Name" || __0 == "Text" || __0 == "Measure") return;' in h,'user image/input safeguard')
    chk('State { Source = current' in h and 'ConditionalWeakTable<TMP_Text, State>' in h,'per-label source retention')
    chk('TranslateGuiLabelCalls' in h and 'm.DeclaringType == typeof(GUI)' in h and 'm.Name == "Label"' in h,'limited IMGUI route')
    chk('GUI.Label(rect, rendered, style);' in h and 'HasKoreanGlyphs' in h and 'EnsureFont' in h,'final display/font only')
    # Third DrawPicker GUI.Label carries Path.GetFileNameWithoutExtension(files[i]); never translate it.
    picker=s.split('void DrawPicker()',1)[1].split('void Stop()',1)[0]
    gui=s.split('void OnGUI()',1)[1].split('// =====',1)[0]
    chk(picker.count('GUI.Label(')==3 and gui.count('GUI.Label(')==2,'exact audited IMGUI GUI.Label ordinal counts')
    chk('Path.GetFileNameWithoutExtension(files[i]), name' in picker,'the filename is third DrawPicker label')
    chk('isPicker && labelOrdinal <= 2' in h and 'isHud && labelOrdinal <= 2' in h,'filename label excluded from transpiler')
    chk('label.text = translated' in h and 'label.text = state.Source' in h,'language restore')
    chk('RenderPoster(' not in h and 'Path.GetFileName(' not in h and '.Value =' not in h,'no mod control/filename modifications')
    chk('hideoutPostersUiHarmony = new Harmony(' in plugin and 'HideoutPostersUiHooks.Enable' in plugin,'Plugin enable')
    chk('HideoutPostersUiHooks.RefreshLanguage()' in plugin,'Plugin language refresh')
    chk('HideoutPostersUiHooks.Disable()' in plugin and 'hideoutPostersUiHarmony?.UnpatchSelf();' in plugin,'Plugin disable')
    # UI string source families are reconstructed from the original, not assumed from reports.
    for src in ['HIDEOUT POSTERS','Search...','PLACEMENT KEYS','fixings: ','curled corner: ','light color: ','light: ','No favorite yet','a poster is already here','FreePlace','DrawPicker','RefreshGrid','UpdateHud']:
        chk(src in s,'source displays '+src)
    return errors

def main():
    p=json.loads(P.read_text(encoding='utf-8'))
    h=HOOK.read_text(encoding='utf-8')
    plugin=PLUGIN.read_text(encoding='utf-8')
    s=REF.read_text(encoding='utf-8-sig')
    errs=problems(p,h,plugin,s)
    assert not errs,errs
    mutation_cases=[]
    def change_profile(label,fn):
        x=copy.deepcopy(p);fn(x)
        assert problems(x,h,plugin,s),label
        mutation_cases.append(label)
    change_profile('delete rule',lambda x:x['channels']['small_ui'].pop(100))
    change_profile('duplicate ID',lambda x:x['channels']['small_ui'][1].update(id=x['channels']['small_ui'][0]['id']))
    change_profile('duplicate English source',lambda x:x['channels']['small_ui'][1].update(source=x['channels']['small_ui'][0]['source']))
    change_profile('wrong mod ID',lambda x:x.update(mod_id='fake'))
    change_profile('wrong version',lambda x:x.update(mod_version='0.5.21'))
    change_profile('bad mode',lambda x:x['channels']['small_ui'][10].update(match_mode='regex'))
    change_profile('delete original poster locale',lambda x:x['channels']['locale'].pop())
    change_profile('remove image-name safeguard by rule',lambda x:x['channels']['small_ui'][20].update(source='Name'))
    def change_code(label,src):
        assert problems(p,src,plugin,s),label
        mutation_cases.append(label)
    change_code('disable source-version guard',h.replace('GetRawConstantValue()','GetRawConstantValueBROKEN()'))
    change_code('intercept all GUI globally',h.replace('m.DeclaringType == typeof(GUI)','m.DeclaringType == typeof(GUIX)'))
    change_code('disable source label restore',h.replace('label.text = state.Source','label.text = state.Applied'))
    change_code('remove guarded editable fields',h.replace('if (__0 == "Name" || __0 == "Text" || __0 == "Measure") return;',''))
    change_code('patch image filenames by mistake',h.replace('isPicker && labelOrdinal <= 2','isPicker && labelOrdinal <= 3'))
    assert len(mutation_cases)==13
    print('OK: original FreePlace source + 216 R003 UI rules (111 exact, 85 segments, 19 templates, 1 R005-corrected regex segment), 15 original locale, 7 UI callbacks, safe language/font bridge; 13 mutation rejections')
    print('Source SHA-256:',hashlib.sha256(REF.read_bytes()).hexdigest())
    print('Limits: static code/data only; no actual C# compile/Harmony execution or runtime UI verification')

if __name__=='__main__':
    try:main()
    except Exception as e:
        print('FAIL:',e,file=sys.stderr);raise
