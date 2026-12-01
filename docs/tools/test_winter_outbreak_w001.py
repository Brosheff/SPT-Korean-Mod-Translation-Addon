#!/usr/bin/env python3
"""Static contract: Winter Outbreak 1.0.1 F12 settings vs original source.

This does not execute BepInEx/ConfigurationManager or validate in-game rendering.
"""
from __future__ import annotations
import json
import re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
UPSTREAM=ROOT/'docs/reference-data/WinterOutbreak-1.0.1/WinterOutbreak-1.0.1.zip'
PROFILE=ROOT/'config-ui/com.harmonyzt.winteroutbreak.json'


def enclosed(text: str, i: int) -> str:
    assert text[i] == '('
    depth=0; string=False; escaped=False
    for j in range(i,len(text)):
        c=text[j]
        if string:
            if escaped: escaped=False
            elif c == '\\': escaped=True
            elif c == '"': string=False
            continue
        if c=='"': string=True
        elif c=='(': depth+=1
        elif c==')':
            depth-=1
            if depth==0: return text[i+1:j]
    raise AssertionError('Unbalanced binding')


def split_arguments(s: str):
    values=[];start=0;depth=0;string=False;escaped=False
    for i,c in enumerate(s):
        if string:
            if escaped: escaped=False
            elif c=='\\': escaped=True
            elif c=='"': string=False
            continue
        if c=='"':string=True
        elif c in '([{': depth+=1
        elif c in ')]}': depth-=1
        elif c==',' and depth==0:
            values.append(s[start:i].strip());start=i+1
    values.append(s[start:].strip())
    return values


def test():
    import zipfile
    with zipfile.ZipFile(UPSTREAM) as z:
        assert z.testzip() is None
        cs={Path(n).name:z.read(n).decode('utf-8-sig') for n in z.namelist() if n.endswith('.cs')}
    assert len(cs)==77, f'Unexpected C# source file count: {len(cs)}'
    assert re.search(r'PluginId\s*=\s*"com\.harmonyzt\.winteroutbreak"',cs['WinterOutbreakPlugin.cs'])
    assert re.search(r'PluginVersion\s*=\s*"1\.0\.1"',cs['WinterOutbreakPlugin.cs'])
    sec=dict(re.findall(r'private\s+const\s+string\s+(\w+Section)\s*=\s*"([^"]+)"',cs['SettingsLayout.cs']))
    expected={}
    for name,source in cs.items():
        if name=='SettingsLayout.cs': continue
        for m in re.finditer(r'\bBindSetting\s*\(',source):
            args=split_arguments(enclosed(source,m.end()-1))
            assert len(args)>=5,(name,args)
            key=re.fullmatch(r'"([^"\\]+)"',args[1]);assert key,(name,args[1])
            descriptions=re.findall(r'"((?:\\.|[^"\\])*)"',args[3]);assert descriptions,(name,args[3])
            ident=(sec[args[0]],key[1]); assert ident not in expected,ident
            expected[ident]=''.join(descriptions)
    assert len(expected)==44, len(expected)
    assert len(sec)==7,sec

    raw=PROFILE.read_text(encoding='utf-8')
    data=json.loads(raw,object_pairs_hook=lambda pairs: unique_pairs(pairs))
    assert {k:data[k] for k in ('schema_version','target_spt','plugin_guid','plugin_name','mod_version')}=={
        'schema_version':1,'target_spt':'4.1.6','plugin_guid':'com.harmonyzt.winteroutbreak','plugin_name':'Winter Outbreak','mod_version':'1.0.1'}
    cats=data['categories'];entries=data['entries']
    assert {x['source'] for x in cats}==set(sec.values()) and len(cats)==7
    assert all(x['translation'] and x['source']!=x['translation'] for x in cats)
    assert len(entries)==44
    seen=set();descriptions=0;options=0
    for item in entries:
        ident=(item['section'],item['key']);assert ident not in seen, ident
        seen.add(ident)
        assert item['source_display_name']==item['key']
        assert item['source_description']==expected[ident],f'Original description mismatch {ident}'
        assert item['translation_display_name'] and item['translation_description']
        assert item['source_description']!=item['translation_description']
        original_numbers=re.findall(r'(?<![A-Za-z])\d+(?:\.\d+)?',item['source_description'])
        translation_numbers=re.findall(r'(?<![A-Za-z])\d+(?:\.\d+)?',item['translation_description'])
        assert original_numbers==translation_numbers,(ident,original_numbers,translation_numbers)
        assert all(not k.endswith('_bilingual') for k in item)
        descriptions+=1
        if ident==('4. Performance','Snow Quality'):
            assert item['values']==[{'source':'High','translation':'높음'},{'source':'Low','translation':'낮음'}]
        else: assert not item['values'],ident
        options+=len(item['values'])
    assert seen==set(expected)
    assert descriptions==44 and options==2
    assert 'public enum SnowShaderQuality' in cs['SnowSurfaceShading.cs']
    enum=re.search(r'public enum SnowShaderQuality\s*\{([^}]+)\}',cs['SnowSurfaceShading.cs']).group(1)
    assert re.findall(r'\b(?:High|Low)\b',enum)==['High','Low']
    config= (ROOT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8')
    manager=(ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
    assert all(s in config for s in ('Resolve(ConfigUiSource','ResolveValue(ConfigUiSource','source_description','source_display_name'))
    assert all(s in manager for s in ('AfterBuildSettingList','AfterObjectToGuiContent','RefreshLanguage'))
    assert not list(ROOT.glob('translations/*WinterOutbreak*'))
    import csv, hashlib
    vfile=ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with vfile.open(encoding='utf-8-sig',newline='') as f:
        rows=[r for r in csv.DictReader(f) if r['filename']==PROFILE.name and r['profile_id']==data['plugin_guid']]
    assert len(rows)==1 and rows[0]['version']=='1.0.1' and rows[0]['profile_type']=='F12'
    assert rows[0]['source_archive_sha256']==hashlib.sha256(UPSTREAM.read_bytes()).hexdigest()
    assert rows[0]['evidence_type'] and rows[0]['checked_on']=='2026-11-25'
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8')
    assert '| '+PROFILE.name+' | 1.0.1 |' in ledger
    supported=(ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    assert '| Winter Outbreak | 1.0.1 |' in supported
    mapper=(ROOT/'build/build_supported_mods.py').read_text(encoding='utf-8')
    # F12-only W001 used a readable standalone label. Once the W002 notification
    # profile exists the alias must point to its stable mod_id to avoid duplicate entries.
    has_notification_profile = (ROOT/'translations/Winter Outbreak.json').exists()
    required_alias = ('com.harmonyzt.winteroutbreak|com.harmonyzt.winteroutbreak' if has_notification_profile
                      else 'com.harmonyzt.winteroutbreak|Winter Outbreak')
    assert required_alias in mapper
    print('PASS WinterOutbreak W001: 77 source C#, 44 F12 keys/descriptions, 7 categories, 2 enum values')
    print('STATIC ONLY: no BepInEx rendering, SPT runtime or game build executed')


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise AssertionError('Duplicate JSON key '+k)
        d[k]=v
    return d

if __name__=='__main__':test()
