"""Scoped static regression for three follow-up UI surfaces; not a runtime proof.

Usage: python docs/tools/test_20261031_nine_mods_followup.py --sources <extracted sources dir>
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]


def find_one(root: Path, basename: str, expected_fragment: str) -> str:
    files = [p for p in root.rglob(basename) if expected_fragment in str(p)]
    if len(files) != 1:
        raise AssertionError(f'{basename}/{expected_fragment}: found {len(files)}')
    return files[0].read_text(encoding='utf-8-sig')


def verify(sources: Path):
    addon = (PROJECT/'src'/'SmallUiLiteralHooks.cs').read_text(encoding='utf-8-sig')
    backpack = json.loads((PROJECT/'translations'/'BackpackGunSlot.json').read_text(encoding='utf-8'))
    casino = json.loads((PROJECT/'translations'/'RippersCasino.json').read_text(encoding='utf-8'))
    transmog = json.loads((PROJECT/'translations'/'transMOGGED.json').read_text(encoding='utf-8'))
    assert backpack['mod_id'] == 'com.20fpsguy.backpackgunslot'
    assert backpack['mod_version'] == '1.0.1'
    assert casino['mod_id'] == 'com.itsripper.ripperscasino'
    assert transmog['mod_id'] == 'com.fums.transmogged'
    b = {v['source']: v['translation'] for v in backpack['channels']['small_ui']}
    c = {v['source']: v['translation'] for v in casino['channels']['small_ui']}
    t = {v['source']: v['translation'] for v in transmog['channels']['small_ui']}
    assert len(b) == 12 and all(b.values())
    assert all(len(k) > 0 and len(v) > 0 for k,v in c.items())
    assert len(c) == len(casino['channels']['small_ui'])
    assert len(t) == len(transmog['channels']['small_ui'])
    assert b['ON PACK'] == '배낭 총기'
    assert b['Fits: '].endswith(' ')
    assert b['shotguns'] == '산탄총'
    assert 'SlotName.Value' not in addon[addon.index('private static int PatchBackpackSlotDisplay'):addon.index('// Aishi 2.0.5: source-audited')].replace('never change Plugin.Caption.Value / SlotName.Value.', '')

    bb = find_one(sources, 'ContainersPanelPatch.cs', 'BackpackGunSlot')
    bt = find_one(sources, 'BackpackSlotTooltip.cs', 'BackpackGunSlot')
    assert 'private void Refresh()' in bb and '_view._headerText.text = _caption' in bb
    assert 'private string _caption;' in bb and 'private string _text;' in bt
    assert 'public void OnPointerEnter(PointerEventData eventData)' in bt
    assert '"Fits: " + string.Join(", ", names)' in bt
    for english in ['pistols', 'SMGs', 'shotguns', 'carbines', 'assault rifles', 'marksman rifles',
                    'sniper rifles', 'machine guns', 'grenade launchers', 'special weapons']:
        assert f'"{english}"' in bt and english in b
    assert 'PatchBackpackSlotDisplay(backpackAssembly)' in addon
    assert 'PatchBackpackSlotDisplay(assembly)' in addon
    assert 'BeforeBackpackSlotTooltip' in addon and 'AfterBackpackSlotRefresh' in addon

    drawing = find_one(sources, 'CasinoDrawing.cs', 'RippersCasino-main/client')
    client = find_one(sources, 'CasinoTransactions.cs', 'RippersCasino-main/client')
    server = find_one(sources, 'CasinoTableService.cs', 'RippersCasino-main/server')
    assert 'private void Label(Rect area, string text, GUIStyle style = null)' in drawing
    assert '_lettering.Draw(' in drawing and 'Label(caption, text' in drawing
    assert 'private string PlayerMessage(string message)' in client
    assert 'private string PlayerError(Exception error)' in server
    assert 'private static int PatchRippersCasinoLabel' in addon
    assert 'var method = type?.GetMethod("Label"' in addon
    assert 'BeforeRippersCasinoLabel(ref string __1)' in addon
    for phrase in ['Casino versions do not match. Update the casino installation.',
                   'Game recovery is required. Your records are saved; check the server log.',
                   'Your last game is still being saved. Close and reopen the casino to retry.']:
        assert phrase in server and phrase in c
    for phrase in ['Previous payment restored.', 'Loading…',
                   'Your saved game could not be opened. Close the casino and check the log.']:
        assert phrase in client and phrase in c
    assert 'TranslateRippersCasinoCashLabel' in addon
    assert '_message =' not in addon[addon.index('private static int PatchRippersCasinoLabel'):addon.index('// Aishi 2.0.5: source-audited')]

    card = find_one(sources, 'Card.cs', 'transMOGGED-1.0.0')
    badge = find_one(sources, 'Badges.cs', 'transMOGGED-1.0.0')
    spotlight = find_one(sources, 'Spotlight.cs', 'transMOGGED-1.0.0')
    assert 'private static string Tip(' in card and 'private static void Build(' in card
    assert 'private static void Show(ItemView view)' in badge
    assert 'public static void Build(' in spotlight and 'private static void Header(' in spotlight
    assert 'new Target("com.fums.transmogged", "transMOGGED", "Transmogged.LookTip", "Show", 1)' in addon
    assert 'new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Card", "Tip", 2)' in addon
    for phrase in ['HIDDEN', 'REAL ITEM', 'LOOKS LIKE', ' PARTS', '<color=#BE96FF>Looks like</color>']:
        assert phrase in t
    assert all('translation_bilingual' not in json.dumps(p) for p in [backpack, casino, transmog])
    print('PASS: 3 UI routes, expected source methods, 12 backpack display strings, exact casino errors, preserved data boundaries')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sources', type=Path, required=True)
    args = parser.parse_args()
    verify(args.sources)
