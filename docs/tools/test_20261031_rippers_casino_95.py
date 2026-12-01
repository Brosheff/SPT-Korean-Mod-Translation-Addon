#!/usr/bin/env python3
"""Focused source-backed RippersCasino UI rule regression (not game or C# execution)."""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PH = re.compile(r'\{([A-Za-z_][A-Za-z_0-9]*|[0-9]+)\}')


def matches(source, mode, text):
    if mode == 'exact':
        return text == source, None
    if mode == 'segment':
        return source in text, None
    if mode not in ('template', 'segment_template'):
        raise ValueError(mode)
    groups = dict.fromkeys(PH.findall(source))
    p = ''
    at = 0
    for token in PH.finditer(source):
        p += re.escape(source[at:token.start()])
        name = token.group(1)
        if groups[name] is None:
            groups[name] = f'g{list(groups).index(name)}'
        p += f'(?P<{groups[name]}>.+?)'
        at = token.end()
    p += re.escape(source[at:])
    if mode == 'template':
        return (m := re.fullmatch(p, text, re.S)) is not None, m
    return (m := re.search(p, text, re.S)) is not None, m


def translate(rows, raw):
    # Mirrors TextRules' rule order for exact/template/segment rules only.
    current = raw
    for r in rows:
        ok, m = matches(r['source'], r.get('match_mode','exact'), current)
        if not ok:
            continue
        translation = r['translation']
        if m:
            for token in PH.findall(r['source']):
                translation = translation.replace('{'+token+'}',m.group('g'+str(list(dict.fromkeys(PH.findall(r['source']))).index(token))))
        mode = r.get('match_mode','exact')
        if mode in ('exact','template'):
            current = translation
        elif mode == 'segment':
            current = current.replace(r['source'],translation)
        else:
            current = current[:m.start()]+translation+current[m.end():]
    return current

CASES = {
    'HIT': '히트',
    'ACCOUNT': '계정',
    'LOADING…': '불러오는 중…',
    'UNAVAILABLE': '이용 불가',
    'REELS RUNNING…': '릴 회전 중…',
    'Action restored.': '이전 행동을 복구했습니다.',
    'Bankroll returned to your balance.': '테이블 자금이 잔액으로 반환되었습니다.',
    'Leaving after this round.': '이번 라운드가 끝나면 퇴장합니다.',
    'Matches your wager': '상대가 같은 금액을 베팅합니다.',
    'Bankroll 100–5000 chips. Unused chips return when you cash out.': '테이블 자금 100~5000칩. 사용하지 않은 칩은 정산할 때 반환됩니다.',
    'Bankroll 4,500 / Net +1,200': '테이블 자금 4,500 / 순손익 +1,200',
    '6 decks · Blackjack pays 3:2 · Dealer stands on soft 17': '카드 덱 6개 · 블랙잭 배당 3:2 · 딜러는 소프트 17에서 스탠드',
    'DEALER 20': '딜러 20',
    'STACK 125': '보유 칩 125',
    'Won +100': '승리 +100',
    'Lost -100': '패배 -100',
    'YOU / PMC': '나 / PMC',
    'KILLA WINS  /  PAID 1,000 CHIPS': 'KILLA 승리 / 1,000칩 지급',
    'KILLA WINS  /  NO WIN': 'KILLA 승리 / 지급 없음',
    'JACKPOT  /  PAID  2,500 CHIPS': '잭팟 / 2,500칩 지급',
    'PAID  2,500 CHIPS': '2,500칩 지급',
    'Cash reserve  150 RUB': '현금 잔액  150 RUB',
    'DEPOSIT / USD': '입금 / USD',
    'No USD available to deposit.': '입금할 수 있는 USD가 없습니다.',
    'Enter USD to deposit. Maximum: 5,000.': '입금할 USD 금액을 입력하세요. 최대: 5,000.',
    'Reserve too small for 1 USD. Choose RUB.': '현금 잔액이 1 USD 미만입니다. RUB를 선택하세요.',
    'Available: 200.\nUse 0 to withdraw only the reserve.': '출금 가능: 200.\n현금 잔액만 출금하려면 0을 입력하세요.',
    'RESULT / 17': '결과 / 17',
    'Betting closes in 12s': '베팅 마감까지 12초',
    'Prize 2,000': '상금 2,000',
    'Enter 1–100 chips': '1~100칩을 입력하세요',
    'BIG BLIND 20': '빅 블라인드 20',
    'PMC\nEmpty chamber': 'PMC\n빈 약실',
    'PMC\nOut': 'PMC\n탈락',
    'PMC\nForfeited': 'PMC\n기권',
    'Net -500': '순손익 -500',
    'Split pot · 2 winners': '분할 팟 · 2명 승리',
    'Restart Tarkov.\n\nYour payment record is protected. Restart Tarkov before using your stash again.': 'Restart Tarkov.\n\n결제 기록은 보호됩니다. 보관함을 다시 사용하기 전에 타르코프를 재시작하세요.',
}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--classification',type=Path,required=True)
    args=parser.parse_args()
    src=args.original/'client'
    assert (src/'CasinoDrawing.cs').exists()
    profile=json.loads((ROOT/'translations/RippersCasino.json').read_text(encoding='utf-8'))
    rows=profile['channels']['small_ui']
    assert len({r['id'] for r in rows})==len(rows)
    assert len({r['source'] for r in rows})==len(rows)
    assert len([r for r in rows if r['id'].startswith('ripperscasino.thirdpass.')])==45
    hooks=(ROOT/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
    assert 'BeforeRippersCasinoLabel(ref string __1)' in hooks
    assert 'RippersCasino.Client.CasinoPlugin' in hooks
    assert 'typeof(Rect), typeof(string), typeof(GUIStyle)' in hooks
    assert 'TranslateRippersCasinoCashLabel' in hooks
    drawing=(src/'CasinoDrawing.cs').read_text(encoding='utf-8-sig')
    assert 'private void Label(Rect area, string text, GUIStyle style = null)' in drawing
    assert '_lettering.Draw(area,' in drawing
    for original,expected in CASES.items():
        actual=translate(rows, original)
        assert actual == expected, f'{original!r}: {actual!r} != {expected!r}'
    # Reject an unrelated UI text, and ensure numeric amounts are never mutated.
    for negative in ['Format 1.0 complete', 'move buy 2', 'SOME TEXT UNAVAILABLE HERE', 'UNKNOWN {literal}',
                     '60% rendering resolution', 'Purchased 75 RUB']:
        assert translate(rows,negative)==negative, negative
    with args.classification.open(encoding='utf-8',newline='') as f:
        judged=list(csv.DictReader(f))
    assert len(judged)==95
    assert all(row['decision'] in ('new_rule','existing_rule','non_target') for row in judged)
    assert all((src/Path(row['file']).name).exists() for row in judged)
    for row in judged:
        path=src/Path(row['file']).name
        lines=path.read_text(encoding='utf-8-sig').splitlines()
        assert 0<int(row['line'])<=len(lines),(path,row)
        assert row['reason'].strip(),row
    print(f'PASS: {len(CASES)} Korean display examples, 6 negative guards, 45 added rules, {len(judged)} source candidates classified')
    print('LIMITATION: simulation of TextRules rule ordering; no C# compilation or in-game UI execution')


if __name__=='__main__':main()
