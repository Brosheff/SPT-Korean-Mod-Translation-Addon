"""Static, source-backed PitFireTeam/ECOTI translation checks (not an in-game test).

Usage:
  python -B docs/tools/test_pit_coti_20261104.py \
    --pit-original /path/to/SPT-PitFireTeam-beta-0.10.3.zip \
    --coti-source /path/to/SPT-COTI-3.4.1
"""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def walk_scalars(value, prefix=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk_scalars(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk_scalars(v, f"{prefix}[{i}]")
    else:
        yield prefix, value


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pit-original", required=True, type=Path)
    p.add_argument("--coti-source", required=True, type=Path)
    a = p.parse_args()
    with ZipFile(a.pit_original) as z:
        prefix = next(x.split("client/friendlyPlugin.cs")[0] for x in z.namelist() if x.endswith("client/friendlyPlugin.cs"))
        client = z.read(prefix + "client/friendlyPlugin.cs").decode("utf-8-sig")
        embedded = z.read(prefix + "client/Localization/EmbeddedEnglishLanguageProvider.cs").decode("utf-8-sig")
        english = json.loads(z.read(prefix + "server/Resources/lang/en.json").decode("utf-8-sig"))

    # Source-level determination: the F12 display name is optionsLang.X["Name"],
    # not Config.Bind's internal key (which is never translated).
    assert 'languageEntry?.TryGetValue("Name", out displayName)' in client and 'DispName = displayName' in client, "DisplayName source declaration not found"
    bindings = {}
    for snippet in re.findall(r'Config\.Bind\(.*?;', client, flags=re.DOTALL):
        m = re.search(r'Config\.Bind\(\s*"[^"]*"\s*,\s*"([^"]+)"', snippet)
        k = re.search(r'optionsLang\.(\w+)\["Description"\]', snippet)
        if m and k:
            assert m.group(1) not in bindings, m.group(1)
            bindings[m.group(1)] = k.group(1)

    config = json.loads((ROOT / 'config-ui/xyz.pit.fireteam.json').read_text(encoding='utf-8-sig'))
    native1 = json.loads((ROOT / 'native-locales/pitfireteam/krx.json').read_text(encoding='utf-8-sig'))
    native2 = json.loads((ROOT / 'native-locales/pitfireteam/kren.json').read_text(encoding='utf-8-sig'))
    assert native1 == native2, 'Pit language aliases disagree'
    assert config['plugin_guid'] == 'xyz.pit.fireteam' and config['mod_version'] == '0.10.3'
    assert len(config['entries']) == 61, len(config['entries'])
    # Two settings use a pre-built ConfigDefinition instead of an inline key.
    for name, key, lang in [
        ('enemyKilledDisplayTimeDefinition', '06 EnemyKilledDisplayTime', 'enemyKilledDisplayTime'),
        ('enemyKilledRetainTimeDefinition', '06 EnemyKilledRetainTime', 'enemyKilledRetainTime'),
    ]:
        assert re.search(r'new ConfigDefinition\(\s*""\s*,\s*"' + re.escape(key) + r'"\)', client)
        assert re.search(r'Config\.Bind\(\s*' + name + r'\s*,[\s\S]{0,400}?optionsLang\.' + lang, client)
        bindings[key] = lang
    assert len(bindings) >= 61, len(bindings)
    assert len(set(x['key'] for x in config['entries'])) == 61
    english_keys = dict(walk_scalars(english))
    korean_keys = dict(walk_scalars(native1))
    assert len(english_keys) == 294, len(english_keys)
    assert not (set(english_keys) - set(korean_keys)), set(english_keys) - set(korean_keys)
    assert {'pitFireTeam.Name', 'pitFireTeam.Description', 'pmcArmbands.Name', 'pmcArmbands.Description'} <= set(korean_keys)
    assert len(korean_keys) == 298, len(korean_keys)
    for x in config['entries']:
        setting = x['key']
        assert setting in bindings, f'F12 key not bound in mod: {setting}'
        lang = bindings[setting]
        path = f'{lang}'
        if path in english:
            original = english[path]
            assert x['source_display_name'] == original['Name'], (setting, 'Name',x['source_display_name'],original['Name'])
            assert x['source_description'] == original['Description'], (setting, 'Description')
        else:
            # Absent from server lang file but defined in English fallback.
            assert lang in {'pitFireTeam', 'pmcArmbands'}, (setting, lang)
            embedded_match = re.search(r'\b' + lang + r'\s*=\s*Entry\(\s*"([^"]+)",\s*"([^"]+)"', embedded)
            assert embedded_match, lang
            assert x['source_display_name'] == embedded_match.group(1)
            assert x['source_description'] == embedded_match.group(2)
        assert x['translation_display_name'] and x['translation_description']
        assert x['translation_display_name'] == native1[lang]['Name']
        assert x['translation_description'].replace('\"','') == native1[lang]['Description'].replace('\"',''), setting
    print(f'OK Pit: {len(config["entries"])} source-bound F12 labels/descriptions, 294 source locale leaves + 4 source-verified embedded fallback leaves, aliases equal')

    profile = json.loads((ROOT / 'translations/ECOTI - Enhanced Clip-On Thermal Imager.json').read_text(encoding='utf-8-sig'))
    assert profile['mod_version'] == '3.4.1' and profile['mod_id'] == 'mod_3b2b877cc80c'
    rows = profile['channels']['locale']
    assert len(rows) == 26 and len({x['key'] for x in rows}) == 26
    ids = set()
    for row in rows:
        item, prop = row['key'].split(' ', 1)
        assert prop in ('Name','ShortName','Description'), row['key']
        assert row['match_mode'] == 'exact' and row.get('seed_missing') is True
        assert row['source'] and row['translation']
        ids.add(item)
    assert len(ids) == 9, len(ids)
    original_cs = '\n'.join(x.read_text(encoding='utf-8-sig') for x in a.coti_source.rglob('*.cs'))
    assert all(item in original_cs for item in ids), 'Some COTI IDs missing in original source'
    assert '["en"] = new LocaleDetails' in original_cs, 'COTI English-only item registration not located'
    adapter = (ROOT / 'server-src/SPT_Mod_Korean_Server/CotiLocales.cs').read_text(encoding='utf-8-sig')
    assert 'OnLoadOrder.PostLoad + 75' in adapter
    assert 'language.Value.AddTransformer' in adapter
    assert 'rule.SeedMissing' in adapter and 'rule.Source' in adapter
    assert 'if (!IsKorean(language.Key)) continue' in adapter
    assert all('"' + x + '"' in adapter for x in ids)
    assert 'if (!installedTemplates.Contains(itemId)) continue' in adapter
    assert 'if (!templateTable.Items.Keys.Any' in adapter
    print(f'OK ECOTI: {len(rows)} exact/seed-missing fields for {len(ids)} verified item IDs; scoped server transformer statically linked')
    print('NOTE: This test checks source/data and static wiring only. No .NET compile, server run, or in-game result is demonstrated.')


if __name__ == '__main__':
    main()
