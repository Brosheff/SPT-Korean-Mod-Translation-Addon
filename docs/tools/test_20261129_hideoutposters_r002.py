"""Hideout Posters 0.5.22 R002: F12 source/loader/display contract.

Static, original-source dependent. No claim of an SPT client execution or Harmony hook.
Usage: python -B docs/tools/test_20261129_hideoutposters_r002.py --source /path/to/HideoutPostersClient.cs
"""
import argparse
import copy
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'config-ui/praedlab.hideoutposters.json'
EXPECTED_CATEGORIES={'Collection','Poster','Free placement','In raid','Look','Range Day'}
EXPECTED_FIXINGS=['Random','Pins','Tape','None']
EXPECTED_LANGUAGE=['Auto', 'Français', 'English', 'Deutsch', 'Español', 'Italiano', 'Português', 'Polski', 'Русский', 'Čeština', 'Türkçe', 'Magyar', 'Română', 'Slovenčina', '中文', '日本語', '한국어']

def parse_bindings(s):
    out=[]
    for lineno,line in enumerate(s.splitlines(),1):
        m=re.search(r'(?:Config|c)\.Bind\("([^"]+)",\s*"([^"]+)"\s*,',line)
        if not m:continue
        if 'new BepInEx.Configuration.ConfigDescription(' in line:
            md=re.search(r'new BepInEx\.Configuration\.ConfigDescription\("((?:[^"\\]|\\.)*)"',line)
        else:
            md=re.search(r'\b(?:Config|c)\.Bind\("[^"]+",\s*"[^"]+",\s*(?:KeyCode\.[\w]+|(?:true|false)|[0-9.]+f?|"[^"]+")\s*,\s*"((?:[^"\\]|\\.)*)"',line)
        if md is None:raise AssertionError(f'Unparsed Config.Bind description at line {lineno}')
        out.append((m.group(1),m.group(2),md.group(1),lineno))
    return out

def errors(p,source):
    out=[]
    def require(cond, msg):
        if not cond:out.append(msg)
    require(p.get('schema_version')==1 and p.get('target_spt')=='4.1.6','schema/SPT')
    require(p.get('plugin_guid')=='praedlab.hideoutposters','GUID')
    require(p.get('mod_version')=='0.5.22','version')
    require(p.get('plugin_name')=='Hideout Posters','plugin name')
    require('source_variants' not in p,'unsupported fallback')
    entries=p.get('entries',[])
    binds=parse_bindings(source)
    require(len(binds)==38,'source bind count')
    require(len(entries)==38,'profile entry count')
    expected={(a,b):desc for a,b,desc,_ in binds}
    actual={(r.get('section'),r.get('key')):r for r in entries}
    require(len(actual)==len(entries),'duplicate section+key')
    require(set(expected)==set(actual),'section/key mismatch')
    categories={c.get('source'):c.get('translation') for c in p.get('categories',[])}
    require(len(categories)==len(p.get('categories',[]))==6 and set(categories)==EXPECTED_CATEGORIES,'categories mismatch')
    for cat,name in categories.items():
        if cat=='Range Day':require(name=='Range Day','product-name category kept')
        else:require(name and re.search('[가-힣]',name),'category translation: '+str(cat))
    for pair,source_desc in expected.items():
        r=actual.get(pair)
        if not r:continue
        require(r.get('source_display_name')==pair[1],'source display guard '+str(pair))
        require(r.get('source_description')==source_desc,'source description guard '+str(pair))
        require(bool(re.search('[가-힣]',r.get('translation_display_name',''))),'translated display name '+str(pair))
        require(bool(re.search('[가-힣]',r.get('translation_description',''))),'translated description '+str(pair))
        require('translation_bilingual' not in r and 'translation_display_name_bilingual' not in r,'no manual bilingual '+str(pair))
        allowed_values={'Fixings':EXPECTED_FIXINGS,'Language':EXPECTED_LANGUAGE}
        vals=r.get('values',[])
        if pair[1] in allowed_values:
            # Korean is already "한국어" in the native list; no translation row is necessary.
            expected_vals=[v for v in allowed_values[pair[1]] if v!='한국어']
            if pair[1]=='Fixings':expected_vals=EXPECTED_FIXINGS
            require([x.get('source') for x in vals]==expected_vals,'source dropdown values '+str(pair))
            for v in vals: require(bool(re.search('[가-힣]',v.get('translation',''))),'dropdown translation '+str(pair)+': '+str(v))
        else: require(not vals,'unexpected dropdown values '+str(pair))
    require(sum(len(x.get('values',[])) for x in entries)==20,'value count')
    return out

def test():
    ap=argparse.ArgumentParser(); ap.add_argument('--source',default=str(ROOT/'docs/reference-data/HideoutPosters-0.5.22/R002/HideoutPostersClient.cs')); args=ap.parse_args()
    source=Path(args.source).read_text(encoding='utf-8-sig')
    p=json.loads(PROFILE.read_text(encoding='utf-8'))
    assert re.search(r'\[BepInPlugin\("praedlab\.hideoutposters",\s*"Hideout Posters",\s*PostersPlugin\.Ver\)\]',source)
    assert 'internal const string Ver = "0.5.22"' in source
    assert 'ConfigurationManagerAttributes' not in source and 'CustomDrawer' not in source
    lang=re.search(r'LangNames\s*=\s*\{([^}]+)\}',source)
    assert lang is not None and re.findall(r'"([^"]+)"',lang.group(1))==EXPECTED_LANGUAGE
    assert 'new BepInEx.Configuration.AcceptableValueList<string>("Random", "Pins", "Tape", "None")' in source
    assert not errors(p,source),errors(p,source)
    # Confirm an actual client display-only bridge exists, instead of assuming config JSON installs itself.
    cp=(ROOT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8')
    hook=(ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
    assert 'TryGetValue(source.plugin_guid' in cp and 'entry.source_description' in cp
    assert 'string.Equals(x.section, source.section' in cp and 'string.Equals(x.key, source.key' in cp
    assert 'ResolveValue(' in cp and 'AfterBuildSettingList' in hook and 'AfterObjectToGuiContent' in hook
    assert 'ConfigDefinition' in cp and 'ConfigEntry' in hook
    # Mutation tests must reject broken data; changing exactly one assertion input each time.
    mutations={}
    x=copy.deepcopy(p);x['plugin_guid']='other.mod';mutations['wrong GUID']=x
    x=copy.deepcopy(p);x['mod_version']='0.5.21';mutations['stale version']=x
    x=copy.deepcopy(p);x['entries'].pop();mutations['missing setting']=x
    x=copy.deepcopy(p);x['entries'][0]['section']='Different';mutations['wrong section']=x
    x=copy.deepcopy(p);x['entries'][0]['source_display_name']='Incorrect';mutations['bad source guard']=x
    x=copy.deepcopy(p);x['entries'][0]['source_description']='Changed tooltip';mutations['bad tooltip guard']=x
    x=copy.deepcopy(p);x['entries'][0]['translation_display_name']='';mutations['missing translation']=x
    x=copy.deepcopy(p);x['entries'].append(copy.deepcopy(p['entries'][0]));mutations['duplicate key']=x
    x=copy.deepcopy(p);x['categories'].pop();mutations['missing category']=x
    x=copy.deepcopy(p);next(r for r in x['entries'] if r['key']=='Language')['values'][0]['source']='Automatic';mutations['changed internal language value']=x
    x=copy.deepcopy(p);next(r for r in x['entries'] if r['key']=='Fixings')['values'].pop();mutations['missing fixing value']=x
    for name,item in mutations.items():assert errors(item,source),(name,'mutation unexpectedly passed')
    assert len(mutations)==11
    print('PASS: 38 exact source F12 entries, 6 sections, 20 dropdown display translations, GUID/version, source guards, loader signatures; 11 injected failures detected')

if __name__=='__main__':test()
