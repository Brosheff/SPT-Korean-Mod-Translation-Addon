"""BodyCamera 1.0.0 R002 F8 setting labels and hover descriptions: static contract."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'docs/reference-data/BodyCamera-1.0.0'
menu_text = (SOURCE / 'BodyCamMenuText.cs').read_text(encoding='utf-8-sig')
menu = (SOURCE / 'BodyCamMenu.cs').read_text(encoding='utf-8-sig')
profile = json.loads((ROOT / 'translations/BodyCamera.json').read_text(encoding='utf-8'))
rows = profile['channels']['small_ui']
source_to_translation = {entry['source']: entry['translation'] for entry in rows}
assert profile['mod_id'] == 'BodyCamera' and profile['mod_version'] == '1.0.0'
assert len(rows) == len(source_to_translation) and len(rows) >= 385  # cumulative rounds add rows
assert len({entry['id'] for entry in rows}) == len(rows)
assert all(entry['match_mode'] == 'exact' for entry in rows)
assert len([r for r in rows if r['id'].startswith('bodycam_menu_r001_')]) == 112
assert len([r for r in rows if r['id'].startswith('bodycam_menu_r002_')]) == 273

# Extract group-setting lookup identifiers independently of our profile.
groups = menu_text.split('Dictionary<string, string[][]> Groups', 1)[1].split('internal static readonly string[] Close', 1)[0]
settings = []
for block in re.findall(r'new\[\]\s*\{([^{}]*)\}', groups, re.S):
    values = re.findall(r'"([^"\n]*)"', block)
    assert len(values) > 2
    settings.extend(values[2:])
assert len(settings) == len(set(settings)) == 121
assert set(settings) <= source_to_translation.keys()

# Original hover help is rendered with a prefix, not as the raw dictionary value.
desc = menu_text.split('Dictionary<string, string[]> Desc', 1)[1]
descriptions = re.findall(r'\{ "([^"\n]*)", new\[\] \{ "([^"\n]*)", "([^"\n]*)" \} \}', desc)
assert len(descriptions) == 77
assert 'BodyCamMenuText.Desc.TryGetValue(hovered, out desc)' in menu
assert 'Text(" — " + desc[lang]' in menu
for key, ru, en in descriptions:
    assert key in settings
    assert ' — ' + en in source_to_translation, (key, en)
    assert ' — ' + ru in source_to_translation, (key, ru)
    assert source_to_translation[' — ' + ru] == source_to_translation[' — ' + en]
    assert source_to_translation[' — ' + en].startswith(' — ')

# Independent expected translations and nonmatching behavior.
for source, expected in {
    'Enabled':'바디캠 활성화',
    'Lens Effects':'렌즈 효과',
    'Third Person Key':'3인칭 카메라 전환 키',
    'Overlay Enabled':'오버레이 표시',
    'Debug Logging':'디버그 로그 기록',
    ' — Camera on the barrel, facing you.':' — 총열에 장착되어 플레이어 쪽을 향하는 카메라로 전환합니다.',
    ' — Explosion shake (up to 50 m).':' — 최대 50m 거리의 폭발에 의해 카메라가 흔들립니다.',
    ' — Камера от 3-го лица.':' — 3인칭 카메라로 전환합니다.',
}.items():
    assert source_to_translation[source] == expected, source
assert not set(('REC', 'PLAY', 'CAM CONNECTED', 'CAM ', 'Profile 1 Key')) & source_to_translation.keys()
assert 'Text(key, row.x' in menu
assert 'hovered = names[r]' in menu
assert '_entries.TryGetValue(grp[k], out ce)' in menu
assert 'if (rows.Count == 0)' in menu
# The R001-only hook remains limited to BodyCamMenu's display helpers.
hook = (ROOT / 'src/BodyCameraMenuHooks.cs').read_text(encoding='utf-8')
assert 'menu.GetMethod("Text"' in hook and 'menu.GetMethod("TextW"' in hook
assert 'private const string ProfileId = "BodyCamera"' in hook
assert 'private const string Channel = "small_ui"' in hook
assert 'profiles.Translate(ProfileId, Channel, s, LocaleMode.Korean)' in hook
assert 'BodyCamOverlay.' not in hook and 'CfgLanguage.Value =' not in hook
print(f'PASS BodyCamera R002: {len(settings)} unique grouped setting names; {len(descriptions)} bilingual help entries; 273 added exact render inputs; no overlay changes')
