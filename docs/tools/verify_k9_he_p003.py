"""P003 source-level validation of nine HE/K9 room names/descriptions.
This intentionally does NOT assert compiled Harmony installation or in-game rendering.
Run: python -B docs/tools/verify_k9_he_p003.py --hideout /path/HideoutExtensions-main.zip --k9 /path/K9Companion-1.5.0.zip
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--hideout',required=True)
parser.add_argument('--k9',required=True)
args=parser.parse_args()

def check(cond,info):
    if not cond: raise AssertionError(info)

def read_files(zip_path,term):
    with zipfile.ZipFile(zip_path) as z:
        return [(n,json.loads(z.read(n).decode('utf-8-sig'))) for n in z.namelist() if n.endswith('.json') and term in n]

sp=read_files(args.hideout,'/spots/')+read_files(args.k9,'/hideoutextensions/')
check(len(sp)==9,f'expect 8 HE and 1 K9 spots, got {len(sp)}')
orig={d['name'].upper():d for n,d in sp}
check(len(orig)==9,'non-unique spot titles')
profile=json.loads((ROOT/'translations/Hideout Extensions.json').read_text(encoding='utf-8'))
check(profile['mod_id']=='jrs.hideoutextensions' and profile['mod_version']=='1.3.0','profile metadata')
rows=profile['channels']['small_ui']
check(len(rows)>=43,f'P003 baseline 43 small_ui rows must be preserved, got {len(rows)}')
check(len(profile['channels']['notifications'])>=17,'P003 baseline 17 notification rows must be preserved')
ids=[r['id'] for r in rows]
check(len(ids)==len(set(ids)),'duplicate row id')
source=[r['source'] for r in rows]
check(len(source)==len(set(source)),'duplicate source, earliest-match ambiguity')
exact={r['source']:r['translation'] for r in rows if r['match_mode']=='exact'}
for name,d in orig.items():
    check(name in exact and any('\uac00'<=c<='\ud7a3' for c in exact[name]),f'missing title {name}')
    desc=d['description']
    check(desc in exact and any('\uac00'<=c<='\ud7a3' for c in exact[desc]),f'missing description {name}')
    check(not re.search(r'(?<!\{)\{[a-z0-9]+\}',exact[desc],re.I),f'unexpected placeholder {name}')
    # Original Panel.Refresh() displays uppercase name and exact unmodified description,
    # wrapping them in TMP formatting tags, then AfterRefresh/TranslateBody peels those tags.
    raw_title=f'<b><size=120%>{name}</size></b>'
    raw_desc=f'<color=#a8a69a>{desc}</color>'
    rendered_title=f'<b><size=120%>{exact[name]}</size></b>'
    rendered_desc=f'<color=#a8a69a>{exact[desc]}</color>'
    check(raw_title.replace(name,exact[name])==rendered_title,f'TMP title integrity {name}')
    check(raw_desc.replace(desc,exact[desc])==rendered_desc,f'TMP description integrity {name}')
check(sum(r['id'].startswith('hex-p003-') for r in rows)==12,'incorrect new row count')
check({r['source'] for r in rows if r['id'].startswith('hex-p003-')}==set(orig).difference({'ANNEX CORRIDOR','ANNEX SOUTH ROOM','ANNEX NORTH ROOM'})|{d['description'] for name,d in orig.items() if name not in {'ANNEX CORRIDOR','ANNEX SOUTH ROOM','ANNEX NORTH ROOM'}},'new rows must cover missing six rooms only')
he_hook=(ROOT/'src/HideoutExtensionsBuildPanelHooks.cs').read_text(encoding='utf-8')
upstream=zipfile.ZipFile(args.hideout)
ui=upstream.read(next(n for n in upstream.namelist() if n.endswith('/Client/OverviewIcons.cs'))).decode('utf-8-sig')
server=upstream.read(next(n for n in upstream.namelist() if n.endswith('/Server/Spots.cs'))).decode('utf-8-sig')
for pattern in ('site.Spot.Name.ToUpperInvariant()', 'site.Spot.Description','body.text = string.Join("\\n", lines);','if (panel != null && text) panel.Refresh();','() => site?.Build()','build.interactable = locked == null && cost.All(r => r.Fulfilled);'):
    check(pattern in ui,f'upstream panel writer or behavior changed: {pattern}')
for pattern in ('foreach (string mod in Directory.GetDirectories(modsFolder))','"hideoutextensions"'):
    check(pattern in server,f'upstream extra spot scanner changed: {pattern}')
for pattern in ('HideoutExtensions.OverviewIcons+Panel','nameof(AfterRefresh)','TranslateBody(source)','TranslateWrapped(line, TitleStart, TitleEnd)','TranslateWrapped(line, DescriptionStart, ColorEnd)','LocaleMode.IsKoreanMode()', 'profiles.Translate(ProfileId, Channel, raw)'):
    check(pattern in he_hook,f'addon consumer changed: {pattern}')
check('buildLabel.text = "BUILD";' in ui,'build control modified')
config=json.loads((ROOT/'config-ui/jrs.hideoutextensions.json').read_text(encoding='utf-8'))
check(config['mod_version'] in ('1.1.0','1.3.0'),'P003 historical / P004 current F12 version')
for unknown in ('UNSEEN NEW ROOM','The original fallback should stay in English.'):
    check(unknown not in exact,'unseen text should remain untouched')
print(f'PASS: 9 original spot definitions, 18 exact title/description source strings, 12 P003 additions preserved; current UI {len(rows)} rows, notifications {len(profile["channels"]["notifications"])}; narrow source/consumer link checked.')
print('NOT RUN: compiled DLL, Harmony runtime, Fika, game HUD, actual visible UI and interactions.')
