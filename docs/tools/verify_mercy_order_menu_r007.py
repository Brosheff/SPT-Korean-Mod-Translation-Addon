"""Source/translation/link static audit for Mercy 1.0.0 R007; NOT C# or game execution."""
import argparse,json,re,hashlib
from pathlib import Path
from zipfile import ZipFile

def method(src, name):
    m=re.search(r'\b(?:private|internal)\s+void\s+'+name+r'\([^)]*\)\s*\{',src)
    if not m: raise AssertionError('missing source method: '+name)
    i=m.end(); depth=1; j=i
    while depth:
        assert j<len(src)
        if src[j]=='{': depth+=1
        if src[j]=='}': depth-=1
        j+=1
    return src[i:j-1]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--original',required=True);a=ap.parse_args()
    root=Path(__file__).resolve().parents[2]
    with ZipFile(a.original) as z:
        original=z.read('Mercy-main/src/Mercy/OrderMenu.cs').decode('utf-8-sig')
        plugin=z.read('Mercy-main/src/Mercy/MercyPlugin.cs').decode('utf-8-sig')
    assert 'PluginVersion = "1.0.0"' in plugin and 'com.mybutthasarash.mercy' in plugin
    for name,count in (('Build',5),('Measure',4),('BuildNote',1)):
        body=method(original,name)
        matches=re.findall(r'\b_[A-Za-z_]+(?:\[[^]]+\])?\.text\s*=',body)
        assert len(matches)==count, (name,count,matches)
    assert original.count('_builtVersion')>=4
    assert '_row.CalcSize(_labels[i])' in original
    assert '_reason.CalcSize(_reasons[i])' in original
    assert '_toast.CalcSize(_noteC)' in original
    data=json.loads((root/'translations/com.mybutthasarash.mercy.json').read_text('utf-8-sig'))
    assert data['mod_id']=='com.mybutthasarash.mercy' and data['target_spt']=='4.1.6'
    rows=data['channels']['small_ui']
    assert len(rows)==107
    assert len({r['source'] for r in rows})==107
    assert len({r['id'] for r in rows})==107
    assert all(r['source']!=r['translation'] and r['match_mode'] in ('exact','template') for r in rows)
    assert next(r for r in rows if r['source']=='Get down')['translation']=='무릎 꿇어'
    labels=['Drop weapons','Drop kit','Armour off','Follow me','Get down','Stay','Stand up','Hands on head','Hands up','Turn around','Let go']
    assert all('"'+x+'"' in original and any(r['source']==x for r in rows) for x in labels)
    templates=[r for r in rows if r['match_mode']=='template']
    for r in templates:
        assert re.findall(r'\{(\w+)\}',r['source'])==re.findall(r'\{(\w+)\}',r['translation']),r['id']
    hooks=(root/'src/MercyOrderMenuHooks.cs').read_text('utf-8')
    integrations=(root/'src/Plugin.cs').read_text('utf-8-sig')
    for condition in ('TranspileBuild','TranspileMeasure','TranspileNote','AfterStyles','AfterDraw',
                      'WriteTag','WriteHint','WriteRow','WriteNote','WriteFooter','RefreshLanguage',
                      'OnAssemblyLoad','UnpatchSelf','PluginVersion'):
        assert condition in hooks,condition
    for condition in ('MercyOrderMenuHooks.Enable','MercyOrderMenuHooks.RefreshLanguage',
                      'MercyOrderMenuHooks.Disable','mercyOrderHarmony?.UnpatchSelf'):
        assert condition in integrations,condition
    assert 'owner.Patch(build' in hooks and 'owner.Patch(measure' in hooks and 'owner.Patch(note' in hooks
    assert 'GUI.Label' not in hooks and 'Orders.Give' not in hooks and 'OrderKind' in hooks
    f12=json.loads((root/'config-ui/com.mybutthasarash.mercy.json').read_text('utf-8-sig'))
    assert len(f12['entries'])==444
    print('OK: Mercy R007 original 5/4/1 GUIContent writes, 11 direct labels, 107 rules, 444 F12 unchanged, hook/registration static contracts')
if __name__=='__main__':main()
