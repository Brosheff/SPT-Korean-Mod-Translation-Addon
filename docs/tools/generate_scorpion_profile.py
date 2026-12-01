#!/usr/bin/env python3
"""Build a Scorpion 1.1.1 addon profile from reviewed, independent Korean drafts.

Run from a source checkout with --original-dir pointing to an unmodified
Scorpion source tree. This is a GPT-side audit/build helper, never a runtime dependency.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

NAMES = {
    'Sanitar':'세니타', 'Killa':'킬라', 'Tagilla':'타길라', 'Reshala':'레샬라',
    'Shturman':'슈트르만','Gluhar':'글루하','Kolontay':'콜론타이','Kaban':'카반'
}
SKILLS = {
    'ARs':('돌격소총','돌격소총'),
    'SMGs':('기관단총','기관단총'),
    'Snipers':('저격소총','저격소총'),
    'Marksman':('지정사수소총','지정사수소총'),
    'Shotguns':('산탄총','산탄총'),
    'Pistols':('권총','권총'),
    'LMGs':('경기관총','경기관총'),
    'Carbines':('돌격 카빈','돌격 카빈')
}


def gun_requirements(english):
    assert '\nRequirements:' in english, english
    extra = english.split('Requirements:',1)[1]
    rows = []
    for raw in extra.splitlines():
        s=raw.strip()
        if not s: continue
        # Gun model is the first standalone description row (used in startedMessageText).
        if ' ' in s and not re.search(r'(>=|<=|==|:|Required)', s) and s != 'Requirements':
            rows.append('  '+s)
            continue
        aliases={'Ergonomics':'인체공학 수치','Sighting Range':'조준 거리',
                 'Recoil Sum':'반동 합계','Magazine Size':'탄창 장탄수','Durability':'내구도',
                 'Weight':'무게','Chassis':'섀시','Handguard':'총열덮개',
                 'Rail Mount':'레일 마운트','Barrel':'총열','Scope':'조준경','Magazine':'탄창'}
        if s=='Silencer Required':rows.append('  소음기 장착 필수');continue
        if s=='Tactical Device Required':rows.append('  전술 장치 장착 필수');continue
        matched=False
        for a,b in aliases.items():
            if s.startswith(a+' ') or s.startswith(a+':'):
                v=s[len(a):].strip().lstrip(':').strip().replace('>=','≥').replace('<=','≤').replace('==','=')
                v=v.replace('Magpul Branded','맥풀 제품').replace('MOD*X Branded','MOD*X 브랜드')
                v=v.replace('SOK-12 Powermag 20-round magazine','SOK-12 파워맥 20발 탄창')
                v=v.replace('Burris Fullfield TAC30','버리스 풀필드 TAC30')
                if v.endswith(' kg'):v=v[:-3]+'kg'
                rows.append('  '+b+' '+v)
                matched=True
                break
        if not matched:raise ValueError('Unrecognized gun requirement: '+s)
    return '\n\n요구 조건:\n'+'\n'.join(rows)


def parse_groups(p):
    res=[]
    for f in sorted(p.glob('*.txt')):
        for block in f.read_text(encoding='utf-8').split('@\n'):
            if not block.strip(): continue
            obj=[]; vals={}
            for line in block.strip().splitlines():
                t,sep,v=line.partition('|')
                if sep!='|' or t not in ('T','D','S','C','F','O','D+','S+'):
                    raise ValueError(f'{f} bad translation row: {line!r}')
                if t=='O': obj.append(v.replace('\\n','\n'))
                else:
                    if t in vals:raise ValueError(f'{f} duplicate field: {t}')
                    vals[t]=v.replace('\\n','\n')
            vals['O']=obj
            res.append(vals)
    return res


def skill_group(english_name, objectives):
    match=re.fullmatch(r'Weapon Proficiency - (ARs|SMGs|Snipers|Marksman|Shotguns|Pistols|LMGs|Carbines)(?: (II|III|IV))?',english_name)
    assert match,english_name
    kind,phase=match.groups()
    noun,_=SKILLS[kind]
    phase_no={None:1,'II':2,'III':3,'IV':4}[phase]
    title=f'무기 숙련도: {noun}'+(f' {phase}' if phase else '')
    if phase_no==1:
        d=f'{noun} 숙련도를 시험하겠어. PMC 무리를 처치하고 돌아와. 쉽진 않겠지만 보상은 제대로 줄게. 다음 도전은 조금 더 어려울 거야.'
        s='기억해. 조준을 침착하게 하고 놈들을 처리해.'
        c='다음 단계에서는 얼마나 잘하는지 보자고. 하하.'
        o=[f'{noun}으로 PMC 처치하기']
    elif phase_no==2:
        d='기본 과제는 통과했군. 이번엔 PMC 무리를 헤드샷으로 처리해. 조금 더 어려울 거야. 다음 도전은 이보다도 더 힘들겠지.'
        s='머리를 조준하고 방아쇠를 당겨. 하하.'
        c='어느 정도 실력은 있나 보군. 하지만 다음 단계에서 진짜 실력을 보게 될 거야.'
        o=[f'{noun}으로 PMC를 헤드샷으로 처치하기']
    elif phase_no==3:
        d='지금까지의 숙련도 시험은 모두 마쳤어. 하지만 이제 지역 보스들을 하나씩 처리해야 해. 대화조차 어려운 놈들이니 쓰러뜨리기는 훨씬 힘들겠지. 모두 없애고 돌아와서 보상을 받아.'
        s='조심해. 이번 일은 결코 쉽지 않을 거야.'
        c=f'좋아, 알았어. 네가 {noun} 다루는 법을 안다는 건 인정할게. 보상 받아 가.'
        o=[f'{NAMES.get(n,n)} 처치하기' for n in ['Sanitar','Killa','Tagilla','Reshala','Shturman','Gluhar','Kolontay','Kaban']]+[f'{noun}으로 모든 표적 처치하기']
    else:
        d=f'{noun} 분야에서 황금의 신이라는 칭호를 얻기 위한 최종 시험이야. 지난번 일을 다시 하되 이번에는 반드시 헤드샷으로 마무리해.'
        s='흔들림 없는 조준, 흔들림 없는 방아쇠, 확실한 보상이지.'
        c=f'내가 지금까지 본 사람 중에 {noun}을 가장 잘 다루는군.'
        o=[f'{NAMES.get(n,n)} 처치하기' for n in ['Sanitar','Killa','Tagilla','Reshala','Shturman','Gluhar','Kolontay','Kaban']]+[f'{noun}으로 모든 표적을 헤드샷으로 처치하기']
    assert len(o)==len(objectives),(english_name,objectives)
    return {'T':title,'D':d,'S':s,'C':c,'O':o}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--original-dir', type=Path,required=True)
    ap.add_argument('--addon-root', type=Path,default=Path(__file__).resolve().parents[2])
    args=ap.parse_args()
    data=args.original_dir/'data'
    en=json.loads((data/'locales/en/ScorpionLocale.json').read_text(encoding='utf-8-sig'))
    quest=json.loads((data/'quests/Scorpion_quests.json').read_text(encoding='utf-8-sig'))
    records=args.addon_root/'docs/records/work-history/20261101-scorpion-retranslation'
    blocks=parse_groups(records/'new-translation-groups')
    expected_manual=122-32
    assert len(blocks)==expected_manual,(len(blocks),expected_manual)
    old=json.loads((args.addon_root/'translations/Scorpion.json').read_text(encoding='utf-8-sig'))
    rows=[]; seen=set(); index=0
    for n,(qid,q) in enumerate(quest.items(),1):
        objkeys=[c['id'] for a in q['conditions'].values() for c in a if c.get('id') in en]
        if 87<=n<=118:
            b=skill_group(en[qid+' name'],objkeys)
        else:
            b=blocks[index];index+=1
        assert len(b['O'])==len(objkeys), (n,en[qid+' name'],len(b['O']),len(objkeys))
        for suffix,short,typ in [('name','T','quest_title'),('description','D','quest_description'),('startedMessageText','S','default'),('successMessagetext','C','default'),('failMessagetext','F','default'),('failMessageText','F','default')]:
            key=qid+' '+suffix
            if key not in en:continue
            trans=b.get(short)
            if trans is None and short in ('D','S'):trans=b.get(short+'+')
            if trans is None:raise ValueError(f'Missing {n} {suffix} ({en[qid+" name"]})')
            if short+'+' in b:trans+=gun_requirements(en[key])
            row={'key':key,'source':en[key],'translation':trans,'match_mode':'exact'}
            if typ!='default':row['display_type']=typ
            if key in seen:raise ValueError('Duplicate: '+key)
            rows.append(row); seen.add(key)
        for key,trans in zip(objkeys,b['O']):
            if key in seen:raise ValueError('Duplicate objective: '+key)
            rows.append({'key':key,'source':en[key],'translation':trans,'match_mode':'exact','display_type':'quest_objective'})
            seen.add(key)
    assert index==len(blocks),('unconsumed',len(blocks)-index)
    assert set(en)==seen,(len(set(en)-seen),len(seen-set(en)))
    assert len(rows)==902, len(rows)
    trader=[r for r in old['channels']['locale'] if r['key'] not in en]
    assert len(trader)==5,[r['key'] for r in trader]
    # The original first trader row inherited item_decorated from an old
    # quest row. The new profile starts with trader names: force exact matching.
    trader[0]['match_mode']='exact'
    old['mod_name']='Scorpion'
    old['mod_version']='1.1.1'
    old['channels']['locale']=trader+rows
    (args.addon_root/'translations/Scorpion.json').write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Scorpion rows',len(rows),'existing trader rows',len(trader),'quests',len(quest),'objective rows',sum('display_type' in r and r['display_type']=='quest_objective' for r in rows))

if __name__=='__main__':main()
