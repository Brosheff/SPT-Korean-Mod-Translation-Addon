#!/usr/bin/env python3
"""R063 누적 번역 회귀검사: 확정 교정/원본 정렬/알려진 오염 패턴만 검사.

이 검사는 사람이 문장 의미를 검수했다는 증명이 아닙니다.
프로젝트 루트 기준으로 실행하거나 임의 위치에서도 실행할 수 있습니다.
"""
from __future__ import annotations

import ast
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'docs/records/audits/weapon_20261102_R063_rule_reaudit'


def table(name: str) -> list[dict[str, str]]:
    with (AUDIT / name).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    corrected = table('confirmed_corrections.csv')
    aligned = table('confirmed_source_alignment.csv')
    reviewed = table('historical_808_rule_recheck.csv')
    assert len(corrected) >= 17 and len(aligned) == 2
    assert len(reviewed) == 808
    profiles = {item['profile'] for item in corrected + aligned + reviewed}
    lookup = {}
    for profile in profiles:
        data = json.loads((ROOT / 'translations' / profile).read_text(encoding='utf-8'))
        values = data['channels']['locale']
        assert len(values) == len({x['key'] for x in values}), ('duplicate keys', profile)
        lookup[profile] = {x['key']: x for x in values}

    # R063 교정 결과를 단순 문자열로 영구 고정하면, 이후 의미 검수에서
    # 감사 근거를 남기고 적법하게 다시 고친 번역도 회귀로 오판한다.
    # 후속 회차의 확인된 수정 이력은 before->after 연쇄와 원문 동일성을 검사한다.
    newer = []
    # 회차별 감사 디렉터리는 작성 날짜가 달라도 R번호 순서로 연결해야 한다.
    # 특정 날짜(20261102)에 고정하면 R076 이후의 합법적인 후속 교정이 회귀로 오판된다.
    directories = sorted(
        (d for d in AUDIT.parent.glob('weapon_*_R0*') if d.is_dir() and re.search(r'_R\d{3}_', d.name)),
        key=lambda d: int(re.search(r'_R(\d{3})_', d.name).group(1)),
    )
    for directory in directories:
        match = re.search(r'_R(\d{3})_', directory.name)
        if not match or int(match.group(1)) <= 63:
            continue
        # R075 이후 감사표는 원문·번역 값을 분리한 열 이름도 사용한다.
        # 역사적 회귀는 수정 전→후의 정확한 연쇄로 검증한다.
        for filename in ('confirmed_corrections.csv', 'same_root_corrections.csv'):
            path = directory / filename
            if path.is_file():
                with path.open(encoding='utf-8-sig', newline='') as handle:
                    for row in csv.DictReader(handle):
                        before = row.get('before', row.get('before_translation'))
                        after = row.get('after', row.get('after_translation'))
                        if before is None or after is None:
                            continue
                        newer.append({**row, 'before': before, 'after': after})

    def apply_review_chain(profile: str, key: str, source: str, initial_translation: str) -> str:
        expected = initial_translation
        for followup in newer:
            if followup.get('key') != key:
                continue
            # 과거 회차 CSV는 프로필을 생략할 수 있으며, 원본까지 같은 행만 연결.
            if followup.get('profile', profile) != profile:
                continue
            if followup.get('source') != source:
                continue
            assert followup['before'] == expected, ('review chain broken', profile, key)
            expected = followup['after']
        return expected

    for change in corrected:
        item = lookup[change['profile']][change['key']]
        expected = apply_review_chain(change['profile'], change['key'], change['source'], change['after'])
        assert item['translation'] == expected, (change['profile'], change['key'])
        assert item['source'] == change['source'], (change['profile'], change['key'], 'source altered unexpectedly')
    for change in aligned:
        item = lookup[change['profile']][change['key']]
        assert item['source'] == ast.literal_eval(change['new_source']), (change['profile'], change['key'], 'original source whitespace regression')
        expected = apply_review_chain(change['profile'], change['key'], item['source'], change['translation_unchanged'])
        assert item['translation'] == expected, (change['profile'], change['key'], 'translation revision chain unexpectedly changed')
    bad_phrases = ('청소봉가','가스관와','가스관는','손잡이을','총몸를',
                   '전술 조명로','표면 처리으로','노리쇠가 탄약 바닥 위로 지나치는 및',
                   '모드.2','사막색 색상 변형입니다.')
    for profile, values in lookup.items():
        for key, item in values.items():
            translated = item.get('translation', '')
            for bad in bad_phrases:
                assert bad not in translated, (profile,key,bad)
    for item in reviewed:
        assert not item['rule_violations'], (item['profile'],item['key'],item['rule_violations'])
    print(f'PASS: R063 confirmed translation chains {len(corrected)}, source alignments {len(aligned)};')
    print(f'PASS: 808 historical rows retain static rule-check evidence, known regression phrases absent')
    print('NOTE: static assertions do not establish source semantics or in-game application')


if __name__ == '__main__':
    main()
