#!/usr/bin/env python3
"""Group original inventory candidates by file and code role (triage, not proof of reviewed)."""
from collections import Counter
from pathlib import Path
import csv
import json

ROOT=Path(__file__).resolve().parents[2]
RECS=ROOT/'docs/records/work-history'
OUT=RECS/'Three-Mods-R007/source-file-matrix.csv'
SPECS={
 'The Judge': ('judge','Hawks-The-Judge-Shotgun-0.1.0/R002'),
 'Lots of Ammo': ('ammo','Lots-of-Ammo-2.0.0/R005'),
 'WTT Legends': ('legends','WTT-Legends-1.0.1/R006'),
}

def classify(label, path, mode):
    p=path.replace('\\','/')
    if label=='The Judge':
        if '/Build/' in p:return ('dev_tool','빌드/에셋 제작 보조 코드, 게임 런타임 경로 아님')
        if p.endswith('Client/JudgeIronSights.cs'):return ('immediate_ui','F9 자세·CustomDrawer 표시/설정 및 내부 동작명 혼재')
        if p.endswith(('Client/JudgeReload.cs','Client/JudgePreviewAmmo.cs')):return ('client_logic','클라이언트 장전/미리보기 식별자·상태 사용, 직접 UI 신규 문구 재확인')
        if p.endswith('Server/Judge.cs'):return ('runtime_preset','WTT 아이템 등록과 Preset.Name 두 개 별도 공급')
        if p.endswith('Server/MordidaOffers.cs'):return ('runtime_assort','아이템/판매처 내부 식별자 기반 상인 판매 등록')
        if '/CustomItems/' in p:return ('locale_supply','19개 ID × 영어 필드 3개; 타 언어와 성능/ID 혼재')
        if p.endswith('bundles.json'):return ('bundle_index','에셋 경로·번들 인덱스, UI 라벨 아님')
    if label=='Lots of Ammo':
        if '/db/CustomItems/' in p:return ('locale_supply','일반 탄약·탄약 팩의 Name/ShortName/Description 공급')
        if '/db/SharedItems/msga/' in p:return ('conditional_locale_supply','MSGA 부재 시 16종 등록, 기존 MSGA 번역 48개 재사용')
        if '/db/SharedLocales/msga/' in p:return ('conditional_global_locale','MSGA 부재 시 Caliber410g 한 줄 등록, 원문은 영어 .410')
        if p.endswith('LotsOfAmmoLoader.cs'):return ('runtime_registration','설치된 MSGA GUID 분기와 WTT 서비스 호출')
        if p.endswith('Server/Mod.cs'):return ('runtime_metadata','로드 순서·GUID·모드 버전과 내부 선언')
        if p.endswith(('src/mod.ts','src/IDHelper.ts')):return ('legacy_source','1.4.0 TypeScript 잔존 자료, 2.0.0 서버 C# 진입점과 구분')
        if p.endswith('bundles.json'):return ('bundle_index','번들 인덱스, UI 문구 아님')
        if p.endswith(('package.json','package-lock.json')):return ('legacy_npm','1.4.0 패키지 메타데이터·의존성, 아이템 화면 문구 아님')
    if label=='WTT Legends':
        if '/Resources/db/CustomItems/' in p and '/bin/' not in p:return ('locale_supply','21종 × 영어 필드 3개; 다른 JSON 속성은 ID/호환성 설정')
        if '/Resources/db/CustomItems/' in p and '/bin/' in p:return ('debug_duplicate','빌드 Debug 복사본, 원본 CustomItems JSON과 내용 일치 여부 검사')
        if p.endswith('EcoQuestHelper.cs'):return ('quest_condition','기존 12개 퀘스트 kill-condition 무기 ID 확장, 신규 대사 없음')
        if p.endswith('WTTLegends.cs'):return ('runtime_registration','WTT CreateCustomItems/AddToTraders 및 퀘스트 수정 호출')
        if '/CustomAssortSchemes/' in p:return ('assort_data','상인 판매량/가격/ID 관련 데이터; UI 고정 문구 공급 아님')
        if '/bundles.json' in p:return ('bundle_index','번들/에셋 경로, UI 문구 공급 아님')
        if p.endswith(('.dll','.pdb')):return ('opaque_binary','컴파일된 DLL/PDB 또는 참조 DLL의 표시 문자열·로드 여부 미검증')
        if '/obj/' in p:return ('generated_build','obj 빌드 캐시·메타데이터, 생성 산출물')
        if '/bin/' in p and p.endswith(('.dll','.pdb')):return ('opaque_binary','컴파일된 DLL/PDB의 런타임 문자열 정적 분석 미실시')
        if '/bin/' in p:return ('generated_build','디버그 배포 메타데이터·정적 자산 사본, 원본 소스와 구분')
    if p.endswith(('.dll','.pdb','.bundle')):return ('opaque_binary','컴파일·에셋 파일의 문자열 표시 미확인')
    if p.endswith(('.md','.txt')):return ('documentation','원본 문서, 게임 문자열 생성 경로와 구분')
    return ('configuration_or_unknown','구성/비사용 자료 후보, 추가 원본 경로 검토 필요')

def main():
    OUT.parent.mkdir(parents=True,exist_ok=True)
    rows=[]
    for label,(tag,rel) in SPECS.items():
        inv=json.loads((RECS/'Three-Mods-R007'/f'{tag}-inventory-reextracted.json').read_text(encoding='utf-8'))
        previous=json.loads((RECS/rel/'handoff.json').read_text(encoding='utf-8'))
        counts=Counter(c['file'] for c in inv['candidates'])
        statuses={c['id']:c['status'] for c in previous['targets']}
        candidate_byfile={}
        for c in inv['candidates']:
            candidate_byfile.setdefault(c['file'],[]).append(c['id'])
        for filename, info in sorted(inv['files'].items()):
            ids=candidate_byfile.get(filename,[])
            status=Counter(statuses.get(i,'missing_from_manifest') for i in ids)
            role, rationale=classify(label,filename,info['mode'])
            rows.append(dict(mod=label,original_path=filename,sha256=info['sha256'],extraction_mode=info['mode'],candidate_count=len(ids),previous_translated=status['translated'],previous_source_kept=status['source_kept'],previous_blocked=status['blocked'],previous_file_review=previous['file_reviews'].get(filename,{}).get('status','missing'),classification=role,evidence_or_open_question=rationale,r007_status='출력 경로 정적 분류·이전 후보 보존; 후보별 의미 검수 및 실게임 검증 별도'))
    with OUT.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print('OK: source-file-matrix',len(rows),'files',sum(int(r['candidate_count']) for r in rows),'candidate occurrences')

if __name__=='__main__':main()
