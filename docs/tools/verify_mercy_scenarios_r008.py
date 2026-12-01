"""Mercy R008 source-backed *static* test. Does not run Harmony or SPT."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile


def validate(root: Path, original: str):
    with ZipFile(original) as z:
        prefix = 'Mercy-main/src/Mercy/'
        preset = z.read(prefix+'Scenarios/ScenarioPresets.cs').decode('utf-8-sig')
        ops = z.read(prefix+'Scenarios/ScenarioOps.cs').decode('utf-8-sig')
        ui = z.read(prefix+'Scenarios/ScenarioUi.cs').decode('utf-8-sig')
        plugin = z.read(prefix+'MercyPlugin.cs').decode('utf-8-sig')
    assert 'PluginVersion = "1.0.0"' in plugin and 'com.mybutthasarash.mercy' in plugin
    review=json.loads((root/'docs/records/work-history/Mercy-1.0.0/R008/R008-data-review.json').read_text('utf-8'))
    profile=json.loads((root/'translations/com.mybutthasarash.mercy.json').read_text('utf-8'))
    assert profile['mod_id']=='com.mybutthasarash.mercy' and profile['mod_version']=='1.0.0'
    rows=profile['channels']['scenario_ui']
    bysource={r['source']:r for r in rows}
    r008rows=rows[:376]  # R008 baseline remains stable across later UI expansions
    assert len(r008rows)==376 and len(bysource)==len(rows) and len({r['id'] for r in rows})==len(rows)
    assert all(r['match_mode']=='exact' and r['source']!=r['translation'] and r['translation'] for r in rows)
    assert len(profile['channels']['small_ui'])==107
    # Original scenario help text embeds literal log-pattern placeholders such as
    # <guard>, which users need when looking up debug messages. Preserve every occurrence.
    import collections
    tokens = lambda value: collections.Counter(re.findall(r'(?<!\{)\{[A-Za-z_0-9]+(?:[^{}]*)?\}(?!\})|</?[A-Za-z][^>]*>', value))
    assert all(tokens(row['source']) == tokens(row['translation']) for row in r008rows)
    for key in ('names','tests','watch','prereq'):
        original_texts=re.findall(r'^\s*'+{'names':'Name','tests':'Tests','watch':'Watch','prereq':'Prereq'}[key]+r' = "((?:\\.|[^"\\])*)"',preset,re.M)
        pairs=review[key]
        assert len(original_texts)==len(pairs)==40,key
        for i,((source,translated),orig) in enumerate(zip(pairs,original_texts)):
            assert source==orig,(key,i)
            assert translated and bysource.get(source,{}).get('translation')==translated,(key,i,source)
    labels=set();opts=set()
    for pat in [r'ParamDef\.(?:Choice|Number)\(\s*"[^"]+"\s*,\s*"([^"]+)"',
                r'\b(?:Health|Ammo|Kit|NerveP|Pers)\(\s*"[^"]+"\s*,\s*"([^"]+)"',
                r'Delay\([^,]+,\s*"([^"]+)"']:
        labels.update(re.findall(pat,preset))
    labels.update(['Distance from you (m)','Separation (m)','Threat or opening after (s)','Seed (0 = off)'])
    for block in re.findall(r'new\[\]\s*\{([^{}]+)\}',preset):
        opts.update(re.findall(r'"([^"]+)"',block))
    for name in ['HealthPresets','AmmoPresets','KitPresets','NervePresets','Personalities']:
        m=re.search(r'\b'+name+r'\s*=\s*\{([^{}]+)\}',ops)
        if m: opts.update(re.findall(r'"([^"]+)"',m.group(1)))
    for name in ['YesNo','OnOff','Openings','Captor']:
        m=re.search(r'\b'+name+r'\s*=\s*\{([^{}]+)\}',preset)
        if m: opts.update(re.findall(r'"([^"]+)"',m.group(1)))
    assert labels==set(review['labels']) and opts==set(review['options']),(len(labels),len(opts))
    assert len(labels)==85 and len(opts)==141
    for k,v in list(review['labels'].items())+list(review['options'].items()):
        if k==v: assert k not in bysource
        else: assert bysource.get(k,{}).get('translation')==v,k
    assert len([r for r in rows if '.label.' in r['id']])==len(labels)-sum(k==v for k,v in review['labels'].items())
    assert len([r for r in rows if '.choice.' in r['id']])==len(opts)-sum(k==v for k,v in review['options'].items())
    for marker in ('private static string BuildMenu()', 'Append(p.Tests)', 'Append(p.Watch)', 'Append(p.Prereq)',
                   'p.Values.Text(d)', 'private static void Draw(Rect r, string text)', '_style.CalcHeight(c, r.width)',
                   'if (_dirty || now - _menuAt > 0.25f)'):
        assert marker in ui,marker
    hooks=(root/'src/MercyScenarioMenuHooks.cs').read_text('utf-8')
    addon=(root/'src/Plugin.cs').read_text('utf-8-sig')
    for marker in ('BuildMenu', 'AfterBuildMenu', 'postfix:', 'PluginVersion',
                   'currentProperty', 'presetParams', 'presetValues', 'valuesText',
                   'RefreshLanguage', 'OnAssemblyLoad', 'UnpatchSelf',
                   '관찰 항목: ', '필요 조건: ', 'LocaleMode.IsKoreanMode()'):
        assert marker in hooks,marker
    for marker in ('MercyScenarioMenuHooks.Enable','MercyScenarioMenuHooks.RefreshLanguage',
                   'MercyScenarioMenuHooks.Disable','mercyScenarioHarmony?.UnpatchSelf()'):
        assert marker in addon,marker
    assert 'owner.Patch(menu, postfix:' in hooks
    for forbidden in ('ScenarioPreset.Name =', 'ParamValues.Is(', 'ParamValues.Step(', 'OrderKind', 'GUI.Label', 'p.Values.Step(', 'p.Name =', 'p.Tests ='):
        assert forbidden not in hooks,forbidden
    f12=json.loads((root/'config-ui/com.mybutthasarash.mercy.json').read_text('utf-8-sig'))
    assert len(f12['entries'])==444
    print('PASS Mercy R008: original preset 40x4 + parameter labels 85 + choices 141, 376 new UI rows, R007 107 and F12 444 preserved; dedicated BuildMenu-only integration (STATIC ONLY)')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original',required=True)
    args=ap.parse_args();validate(Path(__file__).resolve().parents[2],args.original)
