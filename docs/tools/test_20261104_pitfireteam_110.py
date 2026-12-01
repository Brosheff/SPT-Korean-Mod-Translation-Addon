"""Source-grounded PitFireTeam v1.1.0 translation regression (static; no game)."""
from pathlib import Path
import argparse, json,re,zipfile,io

ROOT=Path(__file__).resolve().parents[2]

def leaves(o, p=''):
    if isinstance(o,dict):
        for k,v in o.items():yield from leaves(v,p+'/'+k)
    elif isinstance(o,list):
        for i,v in enumerate(o):yield from leaves(v,p+'/'+str(i))
    else:yield p,o

def load_archive(path):
    with zipfile.ZipFile(path) as z:
        files=z.namelist()
        def get(suffix):
            matches=[f for f in files if f.endswith(suffix)]
            assert len(matches)==1,(suffix,matches)
            return z.read(matches[0]).decode('utf-8-sig')
        return (get('server/Resources/lang/en.json'), get('client/friendlyPlugin.cs'),
                get('server/Services/FriendlyLanguageService.cs'),
                get('server/Services/FriendlyCourierTraderProfile.cs'),
                get('server/Web/Teammates.razor'))

def verify(original):
    english,client,server,courier,web=load_archive(original)
    en=json.loads(english);raw=dict(leaves(en));assert len(raw)==416,len(raw)
    ko1=json.loads((ROOT/'native-locales/pitfireteam/krx.json').read_text('utf-8-sig'))
    ko2=json.loads((ROOT/'native-locales/pitfireteam/kren.json').read_text('utf-8-sig'))
    assert ko1==ko2, 'native Korean aliases differ'
    translations=dict(leaves(ko1))
    assert set(raw)<=set(translations),f'missing paths: {sorted(set(raw)-set(translations))}'
    assert len(translations)==429,len(translations)
    placeholders=re.compile(r'\{\d+(?::[^}]+)?\}')
    for key,text in raw.items():
        target=translations[key]
        assert isinstance(target,str) and target.strip(),key
        assert sorted(placeholders.findall(target))==sorted(placeholders.findall(text)),(key,'format args')
        for tag in ('<b>','</b>','<color','</color>'):
            assert text.count(tag)==target.count(tag),(key,tag)
    # Deliberately unchanged proper-name IDs and close-key are allowed.
    assert {key for key in raw if raw[key]==translations[key]}<= {
        '/socialUi/ProfileTacticSainMan', '/socialUi/ProfileTacticSAINShooter','/socialUi/RenameClose'}
    assert '[BepInPlugin("xyz.pit.fireteam", "PitAlex-PitFireTeam", "1.1.0")]' in client
    assert 'private static string ResolveGameLanguageCode()' in client
    assert 'string observedLanguage = ResolveGameLanguageCode();' in client
    assert 'SquadControlMenuUi.FindInstance()?.RefreshLocalizedText();' in client
    assert 'MergeMissingValues(selected, fallback);' in server
    assert 'LoadLanguageFile(languageDirectory, locale)' in server
    assert 'CourierTraderIdValue = "67d3a28a3d6f4f7dbd09ed13"' in courier
    adapter=(ROOT/'src/PitFireTeamLocaleHooks.cs').read_text('utf-8-sig')
    assert 'private const string AssemblyName = "pitFireTeam"' in adapter
    assert 'private const string ResolveMethodName = "ResolveGameLanguageCode"' in adapter
    assert 'string.Equals(culture, LocaleMode.Bilingual' in adapter
    assert 'string.Equals(culture, LocaleMode.Korean' in adapter
    assert 'File.WriteAllBytes(temporary, incoming)' in adapter
    profile=json.loads((ROOT/'translations/PIT Fireteam.json').read_text('utf-8-sig'))
    assert profile['mod_version']=='1.1.0' and len(profile['channels']['locale'])==5
    for row in profile['channels']['locale']:assert row['source'] in courier,row
    conf=json.loads((ROOT/'config-ui/xyz.pit.fireteam.json').read_text('utf-8-sig'))
    assert conf['mod_version']=='1.1.0' and conf['plugin_guid']=='xyz.pit.fireteam'
    assert len(conf['entries'])==63
    bindings={}
    for snippet in re.findall(r'Config\.Bind\(.*?;',client,flags=re.S):
        key=re.search(r'Config\.Bind\(\s*"([^"]*)"\s*,\s*"([^"]+)"',snippet)
        lang=re.search(r'optionsLang\.(\w+)\["Description"\]',snippet)
        if key and lang:bindings[key.group(2)]=(key.group(1),lang.group(1))
    for var,key,lang in [('enemyKilledDisplayTimeDefinition','06 EnemyKilledDisplayTime','enemyKilledDisplayTime'),('enemyKilledRetainTimeDefinition','06 EnemyKilledRetainTime','enemyKilledRetainTime')]:
        assert 'new ConfigDefinition("", "'+key+'")' in client
        assert re.search(r'Config\.Bind\(\s*'+var+r'\s*,[\s\S]{0,400}?optionsLang\.'+lang,client)
        bindings[key]=('',lang)
    assert len(bindings)==63
    assert set(bindings)=={e['key'] for e in conf['entries']}
    for e in conf['entries']:
        section,lang=bindings[e['key']]
        assert e['section'] in ('*',section),(e['key'],'section')
        assert e['translation_display_name'] and e['translation_description']
        if lang in en:
            assert e['source_display_name']==en[lang]['Name'],(e['key'],'Name')
            assert e['source_description']==en[lang]['Description'],(e['key'],'Description')
            assert e['translation_display_name']==ko1[lang]['Name'],(e['key'],'KO Name')
            assert e['translation_description']==ko1[lang]['Description'],(e['key'],'KO Description')
        else:
            assert lang in ('pitFireTeam','pmcArmbands'),lang
    assert {'03 EnemyTracking','04 FriendlyEncounterChance','04 FriendlyScavEncounters'} <= set(bindings)
    assert '10 LootAllowGearSwapping' not in bindings
    opt=next(e for e in conf['entries'] if e['key']=='14 LoadoutManagement')
    assert {v['source'] for v in opt['values']}=={'Restricted','Immersive','Extreme'}
    assert 'MudSelectItem Value="@("kr")"' not in web
    print('PASS PitFireTeam 1.1.0: 416/416 English language values have Korean counterparts, both aliases match')
    print('PASS: 63 source-bound F12 configs, 5 courier fields, locale adapter source contract, placeholders')
    print('LIMITATION: web editor language selector is en/ru/chs (no Korean option); runtime loading/game behavior untested')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--original',required=True,type=Path)
    a=p.parse_args();verify(a.original)
