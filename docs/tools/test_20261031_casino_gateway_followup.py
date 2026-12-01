#!/usr/bin/env python3
"""Source-backed regression for the RippersCasino display-only translation route.

This does not execute Harmony, the SPT server or the game.  It verifies the
specific source entrypoints and guards against the earlier shared-array mutation.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test(casino: Path, transmog: Path, backpack: Path) -> None:
    source = (ROOT / 'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
    profile = json.loads((ROOT / 'translations/RippersCasino.json').read_text(encoding='utf-8'))
    rules = profile['channels']['small_ui']
    before = {r['source']: r['translation'] for r in rules}
    assert len(before) == len(rules), 'duplicate casino source'
    assert profile['mod_version'] == '1.0.1'
    assert before['Log in with a PMC to use the casino.'] == '카지노를 이용하려면 PMC 캐릭터로 로그인해야 합니다.'
    assert before['Unknown RippersCasino operation.'] == '알 수 없는 카지노 작업 요청입니다.'

    drawing = (casino / 'client/CasinoDrawing.cs').read_text(encoding='utf-8-sig')
    state = (casino / 'server/CasinoService.cs').read_text(encoding='utf-8-sig')
    client = (casino / 'client/CasinoTransactions.cs').read_text(encoding='utf-8-sig')
    assert 'error = "Log in with a PMC to use the casino."' in state
    assert 'throw new ArgumentException("Unknown RippersCasino operation.")' in state
    assert 'Error = e.Message' in state
    assert '_message = PlayerMessage(state.error)' in client
    assert 'Label(new Rect(32, 860, 1100, 32),' in (casino / 'client/CasinoUi.cs').read_text(encoding='utf-8-sig')
    assert 'private void Label(Rect area, string text, GUIStyle style = null)' in drawing
    assert '_lettering.Draw(area, ' in drawing
    # A second renderer would invalidate the single-gateway claim.
    for client_cs in (casino / 'client').glob('*.cs'):
        candidate = client_cs.read_text(encoding='utf-8-sig')
        assert not re.search(r'\bGUI\.Label\s*\(|\bGUILayout\.Label\s*\(', candidate), client_cs.name
        if client_cs.name != 'CasinoDrawing.cs':
            assert '_lettering.Draw(' not in candidate, client_cs.name
    assert 'Label(caption, text, style ?? _button);' in drawing
    assert 'PatchRippersCasinoLabel' in source
    assert 'BeforeRippersCasinoLabel(ref string __1)' in source
    assert 'PatchRippersCasinoLabel(rippersAssembly)' in source
    assert 'PatchRippersCasinoLabel(assembly)' in source
    # No transpilering of casino gameplay methods, no static array writes.
    assert 'new Target("com.itsripper.ripperscasino"' not in source
    assert 'BeforeRippersCasinoDraw' not in source
    assert 'RippersCasinoOriginalDisplayArrays' not in source
    assert 'RippersCasinoClient.Label' not in source  # mistaken wildcard identifier
    assert 'nameof(BeforeRippersCasinoLabel)' in source
    section = source[source.index('private static int PatchTarget('):source.index('private static int PatchStatTrack(')]
    assert 'isCasinoDraw' not in section
    assert 'prefix: null' in section

    # The original static strings are rendered through Label; PageNames is also
    # used as LOG metadata and must not be mutated by a translation hook.
    ui = (casino / 'client/CasinoUi.cs').read_text(encoding='utf-8-sig')
    theme = (casino / 'client/CasinoTheme.cs').read_text(encoding='utf-8-sig')
    metrics = (casino / 'client/PresentationMetrics.cs').read_text(encoding='utf-8-sig')
    for name in ('PageNames', 'CatalogueTitles', 'CatalogueDescriptions', 'FallbackSymbols'):
        assert re.search(r'private static readonly string\[\] ' + name, ui)
        assert (name + '[' in ui and 'Label(' in ui) or name in ('FallbackSymbols', 'PageNames'), name
    assert '(_state?.symbols ?? FallbackSymbols)[i]' in ui
    assert 'Label(new Rect(48, y, 168, Ui.CompactHeight), PageNames[page]' in theme
    assert 'Logger.LogInfo(' in metrics and 'PageNames[page]' in metrics
    assert before['CASINO HOME'] == '카지노 홈'
    assert before['Three reels. Six symbols.'] == '릴 3개, 심볼 6종.'

    # Other plugin routes must stay in place; neither network payloads nor
    # caller-supplied UI state are modified by this change.
    assert (ROOT / 'translations/transMOGGED.json').exists()
    assert (ROOT / 'translations/BackpackGunSlot.json').exists()
    assert 'TransmogDynamicPatchedMethods.Clear();' in source
    assert 'PatchTransmogDynamicDisplay(transmogAssembly)' in source
    assert 'PatchBackpackSlotDisplay(backpackAssembly)' in source
    fika = (transmog / 'transMOGGED.Fika/Module.cs').read_text(encoding='utf-8')
    assert 'Log.LogInfo(' in fika and 'Log.LogError(' in fika
    tooltip = (backpack / 'src/BackpackSlotTooltip.cs').read_text(encoding='utf-8')
    assert 'tooltip.Show(_text, null, .5f);' in tooltip
    assert 'BeforeBackpackSlotTooltip' in source
    print('PASS: casino output gateway/source, one real server-error locale, static arrays unmodified, other mod hooks preserved')
    print('LIMITATION: source-backed static checks only; Harmony compilation/install and game displays unverified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--casino', type=Path, required=True)
    parser.add_argument('--transmog', type=Path, required=True)
    parser.add_argument('--backpack', type=Path, required=True)
    p = parser.parse_args()
    test(p.casino, p.transmog, p.backpack)
