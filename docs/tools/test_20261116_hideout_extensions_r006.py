"""R006 offline source-contract re-audit of Hideout Extensions 1.1.0.

Not a C# compilation, Harmony execution, TMP rendering, or in-game test.
Requires an explicit upstream HideoutExtensions-1.1.0 directory.
"""
import argparse
import collections
import csv
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('original')
args = parser.parse_args()
ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = Path(args.original).resolve()
assert (ORIGINAL/'Client/OverviewIcons.cs').is_file(), 'original client source required'
assert (ORIGINAL/'Server/Spots.cs').is_file(), 'original server source required'

original_overview = (ORIGINAL/'Client/OverviewIcons.cs').read_text(encoding='utf-8-sig')
original_interact = (ORIGINAL/'Client/Interaction.cs').read_text(encoding='utf-8-sig')
original_mover = (ORIGINAL/'Client/AreaMover.cs').read_text(encoding='utf-8-sig')
original_spots = (ORIGINAL/'Server/Spots.cs').read_text(encoding='utf-8-sig')
original_build = (ORIGINAL/'Server/Build.cs').read_text(encoding='utf-8-sig')
hooks = (ROOT/'src/HideoutExtensionsInteractionMoverHooks.cs').read_text(encoding='utf-8')
profile = json.loads((ROOT/'translations/Hideout Extensions.json').read_text(encoding='utf-8'))
config = json.loads((ROOT/'config-ui/jrs.hideoutextensions.json').read_text(encoding='utf-8'))

# Original source creates these separate outputs. The extra hook must not write
# internal build status, action callbacks, or SpotInfo data.
assert 'icon.Label.text = building && at > 0 ? Site.Duration(' in original_overview
assert 'body.text = string.Join("\\n", lines);' in original_overview
assert 'buildLabel.text = "BUILD";' in original_overview
assert 'Button("Close",' in original_overview
assert 'state.InitSelected();' in original_interact
assert 'private static TextMeshProUGUI hint;' in original_mover
assert 'NotificationManager.DisplayWarningNotification(refused);' in original_mover
assert 'AppendErrorToOutput(output, spot.Name + ": " + refused)' in original_build
assert 'Build the {from.Name} first' in original_spots

# R006 addresses source-backed gap: icon Label text can be Korean, but R005 had
# no per-label glyph check or font restoration, unlike the mover hint.
for name in ('ApplyIconLabel', 'RestoreIconFont', 'RestoreIconLabel',
             'RefreshOverviewLabels', 'RestoreOverviewLabels'):
    assert 'void '+name+'(' in hooks
assert 'iconStates = new ConditionalWeakTable<TextMeshProUGUI, IconLabelState>()' in hooks
assert 'NeedsHangulFont(label.font, translated)' in hooks
assert 'if (!korean || string.IsNullOrEmpty(label.text))' in hooks
assert 'RestoreIconLabel(label);' in hooks
assert 'RestoreOverviewLabels();' in hooks
assert 'RefreshOverviewLabels();' in hooks
assert 'label.font = font;' in hooks
assert 'label.font = state.OriginalFont;' in hooks
assert 'owner.Patch(methodTick, postfix:' in hooks
assert not (ROOT/'src/HideoutExtensionsUiHooks.cs').exists(), 'legacy R001/R002 leaked'

# Translation data/F12 unchanged by R006; repeated literal-source checks.
assert profile['mod_id'] == config['plugin_guid'] == 'jrs.hideoutextensions'
assert len(profile['channels']['small_ui']) == 31
assert len(profile['channels']['notifications']) == 17
assert len(config['entries']) == 6
assert len(config['categories']) == 3

inventory = json.loads((ROOT/'docs/records/work-history/20261116_HideoutExtensions_Rebuild_R004/inventory.json').read_text(encoding='utf-8'))
triage = ROOT/'docs/records/work-history/20261116_HideoutExtensions_Rebuild_R006/HE_R006_472_candidates_static_triage.csv'
with triage.open(encoding='utf-8-sig',newline='') as fp: rows = list(csv.DictReader(fp))
assert len(inventory['candidates']) == len(rows) == 472
assert {item['id'] for item in inventory['candidates']} == {item['id'] for item in rows}
counts = collections.Counter(row['audit_class'] for row in rows)
assert sum(counts.values()) == 472
assert counts['server_error_unverified'] == 6
assert counts['control_logic'] == 1
assert all(row['runtime_verified']=='no' for row in rows)
print('PASS: R006 original source/output boundaries, scoped icon-font lifecycle, 472 provisional triage IDs; NOT runtime verified')
print('Triage:',dict(counts))
