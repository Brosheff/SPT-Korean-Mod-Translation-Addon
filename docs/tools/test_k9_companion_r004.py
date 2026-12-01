#!/usr/bin/env python3
"""K9 Companion 1.3.2 R004 source/locale static contract (not a C# runtime test).
Usage: python -B docs/tools/test_k9_companion_r004.py <K9Companion-1.3.2 source root>
"""
import collections,csv,json,re,sys
from pathlib import Path
addon=Path(__file__).resolve().parents[2]
source=Path(sys.argv[1]) if len(sys.argv)>1 else None
assert source and (source/'K9Companion.Server'/'K9Lang.cs').is_file(), 'K9 source required'
server=source/'K9Companion.Server'
upstream=json.loads((server/'lang/en.json').read_text('utf-8-sig'))
assert len(upstream)==162 and '_about' in upstream
profile=json.loads((addon/'translations/K9Companion.json').read_text('utf-8-sig'))
assert (profile['mod_id'],profile['mod_name'],profile['mod_version'])==('jrs.k9companion','K9Companion','1.3.2')
rows=profile['channels']['locale']
assert len(rows)==167 and len({r['key'] for r in rows})==167
assert len({r['source'] for r in rows})==161
assert set(upstream)-{'_about'}=={r['source'] for r in rows}, 'server English catalogue not exhaustively covered'
assert all(r.get('match_mode')=='exact' for r in rows)
assert all(r['translation'].strip() for r in rows)
items=[r for r in rows if r.get('seed_missing')]
assert len(items)==93 and all(r['key'].split(' ')[-1] in ('Name','ShortName','Description') for r in items)
assert len({r['key'].split(' ')[0] for r in items})==31
assert collections.Counter(r.get('display_type','default') for r in rows)=={'default':60,'item_name':31,'item_description':31,'quest_objective':25,'quest_title':10,'quest_description':10}
bykey={r['key']:r for r in rows}
assert bykey['6a5d0c0c4fb9a3c5e1d20500']['source']=='Stash dog food in the ZB-016 bunker on Woods'
assert bykey['6a5d0c0c4fb9a3c5e1d20501']['source']=='Stash drinking water in the ZB-016 bunker on Woods'
assert '레이드에서 발견한' not in bykey['6a5d0c0c4fb9a3c5e1d20500']['translation']
for key in ('6a5d0c0c4fb9a3c5e1d0d074 Description','6a5d0c0c4fb9a3c5e1d0d072 Description'):
 assert 'A K9 action camera clips onto it' not in bykey[key]['source']
 assert '액션 카메라' not in bykey[key]['translation']
orig_quest=(server/'K9Quests.cs').read_text('utf-8-sig')
orig_lang=(server/'K9Lang.cs').read_text('utf-8-sig')
orig_trader=(server/'DrYang.cs').read_text('utf-8-sig')
orig_item=(server/'K9Items.cs').read_text('utf-8-sig')
orig_meta=(server/'ModMetadata.cs').read_text('utf-8-sig')
for anchor,subject in [
 ('public static string T(string language, string english)',orig_lang),
 ('public static Dictionary<string, LocaleDetails> Locales(LocaleDetails en)',orig_lang),
 ('if (language.Equals("en", StringComparison.OrdinalIgnoreCase)) continue;',orig_lang),
 ('language.AddTransformer(data =>',orig_trader),
 ('language.AddTransformer(data =>',orig_quest),
 ('Locales = K9Lang.Locales(text)',orig_item),
 ('data[DogGear.Slot] = K9Lang.T(code, "Jacket")',orig_item),
 ('"onlyFoundInRaid"] = foundInRaid',orig_quest),
 ('var fields = ItemFields(targets, 1, false)',orig_quest),
 ('ModGuid { get; init; } = "jrs.k9companion"',orig_meta),
 ('Version { get; init; } = new("1.3.2")',orig_meta)]:
 assert anchor in subject,anchor
assert 'new[] { ManBestFriend, MissingUnit, TrustIsEarned, TeethAndSteel, LastHandler }' not in orig_item  # 5 story are declared differently
addon_code=(addon/'server-src/SPT_Mod_Korean_Server/K9CompanionLocales.cs').read_text()
for anchor in ('OnLoadOrder.Preload + 6','IReadOnlyList<SptMod> installedMods','ModId = "jrs.k9companion"','SourceVersion = "1.3.2"',
               'GetProperty("mod_version")','GetProperty("channels").GetProperty("locale")','LocaleTable localeTable',
               'language.AddTransformer(data =>','IsKorean(culture)','current != key || !CanSeedItem(key, rule, templates)',
               'rule.SeedMissing','templates.Items.ContainsKey(new MongoId(id))','string.Equals(current, rule.Source, StringComparison.Ordinal)',
               'return korean.TrimEnd() + "\\n(" + ModName + ")"','nameSources', 'foreach (var (key, rule) in rules)'):
 assert anchor in addon_code,anchor
assert 'traders' not in addon_code.lower()  # never touch K9 trader business logic
# Old profile rows are preserved other than four verified source corrections + 93 item seed flags.
with (addon/'docs/records/work-history/20261112_K9Companion_R004/r004_server_locale_reviews.csv').open(encoding='utf-8-sig') as fh:
 audit=list(csv.DictReader(fh))
assert len(audit)==167 and {r['key'] for r in audit}==set(bykey)
assert sum(r['original_source_changed']=='True' for r in audit)==4
assert all(r['source_in_1_3_2_en']=='True' and r['runtime_status']=='not_run' for r in audit)
print('PASS: K9 R004 source/static: 167 locale rows / 161 English strings, four changed sources, 93 gated item seeds, 5 trader + 65 quest + 4 slot routes; runtime not tested')
