#!/usr/bin/env python3
"""K9 1.1.0 display hook/build safety source regression checks (not a game test).

Usage: python docs/tools/test_20261104_k9_build_safety.py \
        /path/to/extracted/K9Companion-1.1.0/K9Companion
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = (ROOT / "src/K9CompanionUiHooks.cs").read_text(encoding="utf-8")
PLUGIN = (ROOT / "src/Plugin.cs").read_text(encoding="utf-8")
GENERAL = (ROOT / "src/SmallUiLiteralHooks.cs").read_text(encoding="utf-8")
DATA = json.loads((ROOT / "translations/K9Companion.json").read_text(encoding="utf-8"))
errors = []

def require(condition, message):
    if not condition:
        errors.append(message)

require(DATA["mod_id"] == "jrs.k9companion" and DATA["mod_version"] == "1.1.0", "Wrong K9 mod/version")
require(len(DATA["channels"]["small_ui"]) == 162, "Changed K9 small_ui rows unexpectedly")
require(len(DATA["channels"]["locale"]) == 167, "Changed K9 locale rows unexpectedly")
# DogScreen is UI *and* the inventory builder. Its IL must not be rewritten.
require(not re.search(r'new\s+LiteralScope\s*\(\s*"K9Companion\.DogScreen"', HOOK),
        "Dangerous wildcard/transpiler still patches DogScreen inventory/UI construction")
for name in ('Build', 'ShowSlot', 'ShowStats', 'BuildBehaviour', 'BuildKennel', 'Refresh'):
    require(not re.search(r'new\s+LiteralScope\s*\(\s*"K9Companion\.DogScreen"\s*,\s*"'+name+r'"', HOOK),
            "DogScreen method still has a literal transpiler: " + name)
# Keep the original final-render pipeline, including the tab title.
for marker in ('total += Install(text, nameof(BeforeText), true);',
               'total += Install(status, nameof(BeforeText), true);',
               'total += Install(refresh, nameof(AfterRefresh), false);',
               'total += InstallTab(addTab);',
               'TranslateLabel(t.GetField("Title", flags)',
               'TranslateLabel(t.GetField("Detail", flags)',
               'TranslateLabel(item as TMP_Text);',
               'new Harmony("spt.korean.modtranslation.addon.k9-display")'):
    require(marker in HOOK or marker in PLUGIN, "Missing display-only hook: " + marker)
require('K9Companion.DogScreen' not in re.findall(r'new\s+Target\([^;]+', GENERAL),
        "Other small-UI family appears to install a second DogScreen patch")
# A K9 text/Regex translation exception must not escape into DogScreen.Build.
translate_body = HOOK.split('private static string Translate(string source)', 1)[-1].split('private static void BeforeText', 1)[0]
for marker in ('try', 'catch (Exception ex)', 'return source;', 'profiles.Translate(ProfileId, Channel, source)',
               'K9UI:translation-exception'):
    require(marker in translate_body, "K9 translation is not fail-open: " + marker)

if len(sys.argv) == 2:
    upstream = Path(sys.argv[1])
    main = (upstream / "DogScreen.cs").read_text(encoding="utf-8")
    kennel = (upstream / "DogScreen.Kennel.cs").read_text(encoding="utf-8")
    tab = (upstream / "DogTab.cs").read_text(encoding="utf-8")
    build = main.split('private void Build(InventoryScreen', 1)[-1].split('private void ShowDog', 1)[0]
    steps = ('ShowDog(atHome);', 'ShowSlot(items);', 'ShowStats(items);', 'BuildBehaviour();', 'BuildKennel();', 'Refresh();')
    positions = [build.find(step) for step in steps[:-1]] + [build.find("\n            Refresh();")]
    require(all(p >= 0 for p in positions) and positions == sorted(positions),
            "K9 upstream Build call order changed; update the safety assessment")
    require('catch (Exception e) { Plugin.Log.LogError("DOG tab couldn\'t be drawn: " + e); }' in main,
            "K9 upstream Build exception behavior changed")
    require('private TextMeshProUGUI Text(string text' in main and 'label.text = text;' in main,
            "K9 Text interception point changed")
    require('private void Status(string text)' in kennel and 'statusLine.text = text;' in kennel,
            "K9 status interception point changed")
    require('private void Refresh()' in main and 'RefreshKennel();' in main,
            "K9 final Refresh pipeline changed")
    require('a.Title.text = a.Text();' in kennel and 'a.Detail.text = locked ?? a.Info();' in kennel,
            "K9 action final text pipeline changed")
    require('label.text = "DOG";' in tab, "K9 tab source literal changed")
    print('UPSTREAM: verified Build order, original caught exception, display destinations')
elif len(sys.argv) > 2:
    errors.append('Expected zero args, or one path to extracted K9 source folder')

if errors:
    raise AssertionError('\n'.join(errors))
print('PASS: K9 core inventory constructors have no literal transpilers, dynamic output is rendered through guarded display hooks; 162 small_ui + 167 locale rows retained (static audit only)')
