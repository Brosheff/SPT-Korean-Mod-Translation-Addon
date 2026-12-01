# Russian SF Pack 2.0.2 — R005 SVCh/SVDM 공급·표시 경로

## 문서 및 기준
이번 입력: `Russian-SF-Pack-2.0.2.zip`; 이전 누적 애드온: R004. 현행 `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`를 기준으로 검토했습니다. 번역 프로필 `mod_id=mod_628a0eba3644`, `mod_version=2.0.2`는 수정하지 않습니다. 원본 csproj의 1.0.1 및 선언 SPT `~4.0.13`은 별도 증거로 구분합니다.

## B-0 / B-2 공급과 로더, 편집 명세
- 서버 원본 `RussianSFPack.OnLoad()` → `wttCommon.CustomItemServiceExtended.CreateCustomItems(assembly)` → `Resources/db/CustomItems/{SVCH,SVDM}.json`의 `locales.en.{name,shortName,description}` → SPT 로케일 `<ID> Name/ShortName/Description` (WTT 구현·실제 출력은 미실행).
- 애드온 `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply`(실제 raw 키 및 영어 source 일치 조건) → `LocaleDisplayRules.Select`; `translations/Russian Special Forces Pack.json`의 기존 `locale` 60행을 재사용합니다.
- `kr` 이름=번역 Name, 설명=`[영어 Name]` + 한국어 Description + `(Russian Special Forces Pack)`; `kr-en` 이름=한국어 Name+개행 영어 Name, 설명=kr와 동일; `en`은 원문. 원문 유지 약칭은 중복 병기하지 않습니다. 로더 코드에서 유도한 기대값이지 게임 렌더링 증거가 아닙니다.
- 새 훅/로케일 행/서버 수정 없이 기존 번역을 검수합니다. 원본 장비 ID·상점·퀘스트·아이템 호환·저장값은 변경하지 않습니다. WTT 실제 로케일·설치 DLL·모드 로드 순서·최종 게임 표시가 확보되지 않았으므로 적용 완료로 판정하지 않습니다.

## B-1 동일 키의 복수 공급원: SVCh와 ORSIS
`6aa1c6a6a10e3944e7f07fd8`는 SVCh 데이터에서는 `SVCh 7.62x54R 450mm barrel`, `Barrel for the SVCh rifle, 450mm length.`이고 ORSIS 데이터에서는 `ORSIS 12.7 .50 BMG 24-inch barrel` 등 별개의 구경·총열 정보입니다. 현재 번역 프로필은 SVCh 기준 Name/ShortName/Description으로 작성되어 있습니다. **원문 의미가 다르므로 같은 번역으로 병합하거나 source_variants로 처리하면 안 됩니다.** 실제 WTT 로딩 순서·최종 등록 아이템 템플릿 및 게임 raw locale이 없어서 충돌 3개는 여전히 보류합니다.

## B-3 원본 공급원과 출력 지점 교차 조사
현행 JSON `SVCH.json` 8종×3=24개, `SVDM.json` 12종×3=36개, 총 20종·60개 locale 필드가 있습니다. 60개 프로필 `source`가 원본과 일치합니다. SVCh 450mm 총열의 3개는 영어가 일치해도 다른 ORSIS 원문이 같은 ID에 공급될 수 있어 **실제 적용 근거 미확보**입니다. 동일 내용을 담은 빌드/Debug 사본은 별도 파일이며 새 아이템이 아닙니다.
- `SVDM.json` 중 VPO-205 상부 총열덮개는 원본 그대로 VPO-205 명칭을 유지했습니다. 이 파일에 위치한다는 이유만으로 SVDM 부품으로 변경하지 않습니다.
- `SVDS Railed dust cover`는 이름의 SVDS와 설명의 SVDM 표기가 다른 원본입니다. 한국어도 원문의 각 부분에 따라 SVDS/SVDM을 유지하고 출처 불일치로 기록합니다. 원본의 설명과 다르다는 이유로 사용자 승인 없이 오역으로 바꿔쓰지 않습니다.
- WTT 등록 이후 실제 SPT raw locale/다른 모드와의 중복 ID 처리 결과가 없으며 결과의 렌더링은 미확인입니다.

## B-4 언어별 출력 및 원본 기능 보존
예시 SVCh 총구제퇴기: kr Name=`SVCh 7.62x54R 총구제퇴기`, kr-en Name=`SVCh 7.62x54R 총구제퇴기\n(SVCh 7.62x54R muzzle brake)`; en Name=`SVCh 7.62x54R muzzle brake`. 아이템 설명에는 모드명이나 영어 머리말을 프로필 본문에 직접 삽입하지 않습니다. 인게임 무기 장착·모드 실행·퀘스트 무기 조건·상인 판매·저장 기능은 미실시이며 코드 자체는 변경하지 않았습니다.
