#!/usr/bin/env python3
"""Static audit of K9 1.1.0 failed-section recovery; NOT game or C# runtime proof."""
from pathlib import Path
import re, sys
root = Path(__file__).resolve().parents[2]
addon = (root / 'src/K9CompanionUiHooks.cs').read_text(encoding='utf-8')
original = (Path(sys.argv[1]) / 'DogScreen.cs').read_text(encoding='utf-8')

assert 'ShowDog(atHome);\n            if (atHome) ShowSlot(items);\n            else ShowRaidJacket();\n            ShowStats(items);\n            BuildBehaviour();\n            BuildKennel();\n            Refresh();' in original
assert 'catch (Exception e) { Plugin.Log.LogError("DOG tab couldn\'t be drawn: " + e); }' in original
# The observed blank panel can only correspond to early termination of Build;
# these two adapters execute between the dog image and all later settings.
assert 'total += InstallSectionRecovery(screen, "ShowSlot", 1);' in addon
assert 'total += InstallSectionRecovery(screen, "ShowStats", 1);' in addon
recovery_calls = re.findall(r'InstallSectionRecovery\(screen, "([A-Za-z]+)", (\d+)\)', addon)
assert recovery_calls == [('ShowSlot', '1'), ('ShowStats', '1')], recovery_calls
body = addon.split('private static int InstallSectionRecovery(', 1)[1].split('private static int PatchLiteralScopes',1)[0]
for token in ('m.DeclaringType == screen', 'm.GetParameters().Length == parameterCount',
              'patcher.Patch(method, finalizer:', 'nameof(AfterSectionFailure)',
              'private static Exception AfterSectionFailure(Exception __exception, MethodBase __originalMethod)',
              'if (__exception == null) return null;',
              'if (!active || !LocaleMode.IsKoreanMode()) return __exception;',
              'K9UI:section-failed:', 'return null;'):
    assert token in body, token
assert 'new LiteralScope("K9Companion.DogScreen"' not in addon
assert 'K9Companion.DogScreen' in addon
assert 'total += Install(text, nameof(BeforeText), true);' in addon
assert 'total += Install(refresh, nameof(AfterRefresh), false);' in addon
assert 'total += Install(status, nameof(BeforeText), true);' in addon
print('PASS: original Build abort chain verified; narrow Korean-only finalizers on ShowSlot/ShowStats; original non-Korean exceptions preserved (static source test, not compiled)')
