#!/usr/bin/env python3
"""Static-only R001 test: source trader identity, translation, odds audit and unchanged APIs."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'docs/reference-data/SPT-GamblerTrader-2.0.1'
REC = ROOT / 'docs/records/work-history/SPT-GamblerTrader-2.0.1/R001'

def main():
    source = json.loads((REF / 'db/base.json').read_text('utf-8'))
    data = json.loads((ROOT / 'translations/SPT-GamblerTrader.json').read_text('utf-8'))
    guid = 'com.hood.gamblertrader'
    assert data['mod_id'] == guid and data['mod_version'] == '2.0.1'
    assert 'new("2.0.1")' in (REF / 'ModMetadata.cs').read_text('utf-8-sig')
    assert 'ModGuid { get; init; } = "com.hood.gamblertrader"' in (REF / 'ModMetadata.cs').read_text('utf-8-sig')
    rows = data['channels']['locale']
    # R001's five trader rows are a preserved prefix of cumulative R006 locale rows.
    assert len(rows) >= 5
    trader_rows = rows[:5]
    fields = ['FullName', 'FirstName', 'Nickname', 'Location', 'Description']
    assert [x['key'] for x in trader_rows] == [source['_id'] + ' ' + field for field in fields]
    expected = [source['name'], 'Gambler', source['nickname'], source['location'], 'Welcome warrior! I have many loot boxes for sale if you wish to try your luck.']
    for row, original in zip(trader_rows, expected):
        assert row['source'] == original
        assert row['translation'] and row['translation'] != original
        assert row['display_type'] == 'default' and row['match_mode'] == 'exact'
        assert 'seed_missing' not in row and 'source_variants' not in row
    trader = (REF/'GamblerTrader.cs').read_text('utf-8-sig')
    helper = (REF/'AddCustomTraderHelper.cs').read_text('utf-8-sig')
    assert 'AddTraderToLocales(traderBase, "Gambler", "Welcome warrior! I have many loot boxes for sale if you wish to try your luck.")' in trader
    for field in fields:
        assert '${newTraderId}' not in helper
        assert f'newTraderId}} {field}' in helper
    assert 'localeKvP.AddTransformer(' in helper
    assert 'overlay.Apply(__0, raw, result, count, english);' in (ROOT/'src/AddonBridge.cs').read_text('utf-8-sig')
    assert 'if (!LocaleMode.IsKoreanCulture(locale)) return;' in (ROOT/'src/ClientLocaleModOverlay.cs').read_text('utf-8-sig')
    audit = json.loads((REC/'R001-OddsAudit.json').read_text('utf-8'))
    total = audit['totals']
    assert (total['box_definitions'], total['active_default'], total['placeholders'], total['dynamic_descriptions'], total['unique_placeholder_names'], total['unavailable']) == (129, 120, 785, 119, 104, 0)
    assert len(audit['items']) == 129
    assert '로케일' in (ROOT/'note/번역지원모드목록.md').read_text('utf-8')
    assert "Hood's Gambler Trader" in (ROOT/'note/번역지원모드목록.md').read_text('utf-8')
    print('PASS: 5 trader locale rows, original registration path, 129 default odds descriptions, and support list (static only)')

if __name__ == '__main__': main()
