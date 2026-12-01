#!/usr/bin/env python3
"""Targeted regression for five Aishi-issued quests supplied by ISB SF 2.0.2."""
import argparse
import copy
import json
from pathlib import Path

QUEST_TRADER_ID = "690766de550bc322a810ea1e"


def source_items(sf):
    root = sf / 'Server/db/CustomQuests' / QUEST_TRADER_ID
    en = json.loads((root / 'Locales/en.json').read_text(encoding='utf-8'))
    quests = json.loads((root / 'Quests/quest_definitions.json').read_text(encoding='utf-8'))
    assert len(quests) == 5 and all(q['traderId'] == QUEST_TRADER_ID for q in quests.values())
    conditions = set()
    def visit(node):
        if isinstance(node, list):
            for child in node:visit(child)
        elif isinstance(node, dict):
            if 'conditionType' in node and 'id' in node:conditions.add(node['id'])
            for child in node.values():visit(child)
    for q in quests.values():visit(q.get('conditions'))
    return en, conditions


def verify(profile, en, conditions):
    rows = profile['channels']['locale']
    index = {}
    for r in rows:index.setdefault(r['key'], []).append(r)
    missing=[]
    errors=[]
    covered=0
    for key,text in en.items():
        if not text:continue
        expected='quest_title' if key.endswith(' name') else 'quest_description' if key.endswith(' description') else 'quest_objective' if key in conditions else 'default'
        entries=index.get(key,[])
        if not entries:
            missing.append(key)
            continue
        if not any(row.get('source')==text and row.get('translation') and row.get('display_type','default') == expected
                   and row.get('match_mode')=='exact' and row.get('translation_bilingual') is None for row in entries):
            errors.append(key)
        else:covered+=1
    return covered, missing, errors


def main(sf, profile_path):
    en, conditions = source_items(sf)
    profile=json.loads(profile_path.read_text(encoding='utf-8'))
    covered, missing, errors=verify(profile,en,conditions)
    assert (covered,len(missing),len(errors))==(24,0,0),(covered,missing,errors)
    # Deliberately break one of the screenshot-proven fields to check detector strength.
    key='5f369eeac01a188bc7dc06d0 description'
    for kind in ('missing','english_mismatch','wrong_display_type','empty_translation'):
        damaged=copy.deepcopy(profile)
        rows=damaged['channels']['locale']
        target=next(r for r in rows if r['key']==key)
        if kind=='missing':rows.remove(target)
        if kind=='english_mismatch':target['source']='(WRONG) '+target['source']
        if kind=='wrong_display_type':target['display_type']='item_description'
        if kind=='empty_translation':target['translation']=''
        check=verify(damaged,en,conditions)
        assert check[1] or check[2],f'Error not detected: {kind}'
    print('PASS: 24 core quest rows exact / 4 negative tests detected')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sf',type=Path,required=True)
    parser.add_argument('--profile',type=Path,required=True)
    a=parser.parse_args()
    main(a.sf,a.profile)
