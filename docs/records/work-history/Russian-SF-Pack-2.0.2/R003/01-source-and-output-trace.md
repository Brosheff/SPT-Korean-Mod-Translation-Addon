# Russian SF Pack 2.0.2 R003 — 실제 등록과 출력 경로(B-0~B-4)

## 문서 및 기준
- `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`의 현행 요구를 확인했습니다.
- 기준 소스: `Russian-SF-Pack-2.0.2.zip`; 누적 애드온: R002. 원본 내부 csproj Version 1.0.1 및 대상 SPT `~4.0.13`은 배포 ZIP 이름/현재 번역 프로필의 2.0.2와 동일한 검증 수준이 아닙니다. 실제 실행 DLL 버전·4.1.6 호환성 미확인.
- 대상: `VSSK.json` 9종, `ORSIS_127x99.json` 8종, `Ammo/127x55_ST130.json` 2종 = 19종·57 로케일 발생 위치. 프로필 `mod_628a0eba3644`, 버전 2.0.2, WTT CommonLib 의존.

## B-0/B-2 원문 공급과 번역 적용 지점
- `RussianSFPack.cs`의 `RussianSFPack.OnLoad()` → `wttCommon.CustomItemServiceExtended.CreateCustomItems(assembly)`가 이 모드의 `Resources/db/CustomItems` 내 최상위 아이템 ID와 `locales.en.name/shortName/description`을 WTT 아이템 DB의 `<ID> Name/ShortName/Description`에 공급할 것으로 정적 확인했습니다.
- `CreateCustomAssortSchemes(assembly)`는 프라퍼 상인 판매 등록, `EcoQuestHelper.ModifyQuests()`는 기존 퀘스트 무기 조건 처리이며 이번 57개 명칭/설명의 직접 공급원이 아닙니다.
- 애드온 `src/AddonBridge.cs`의 `AfterMerge` → `src/ClientLocaleModOverlay.cs`의 `Apply` → `LocaleDisplayRules.Select`에 `translations/Russian Special Forces Pack.json`의 `locale` 행을 공급합니다. 키·원문 일치, 필요시 `source_variants`의 정확 일치만 허용합니다.
- 기능 보존: 원본 모드 JSON·아이템 속성·슬롯·상인 판매·서버 로직·C# 훅은 전혀 수정하지 않습니다.

## B-3 공급원과 별도 표시 경로 대조
- 원본 3개 JSON에서 19×3=57개 영어 로케일 필드를 추출하고 `02-item-field-review.csv`에 보관했습니다. 기존 애드온에서 같은 ID의 현재 로케일 행에 연결했습니다.
- 독립 출력 조회: 아이템의 UI 표시명/단축명/설명은 WTT 등록 후 클라이언트 로케일 병합을 통한 경로이며, 이번 세 JSON에서 클라이언트 자체 텍스트 UI나 새 퀘스트 직접 대사는 확인되지 않았습니다.
- 현행 루트 JSON과 `bin/Debug/-1.0.1/Resources/db/CustomItems` 사본 4종의 파일 해시는 일치합니다. `-1.0.0` VSSK JSON은 다른 영문 데이터이며 현행 배포의 최종 공급원으로 가정하지 않습니다.
- 정적 일치 분류: source 완전 일치 **52개**, 최신 원본이 `source_variants`에 해당 **2개**, 동일 아이템 ID를 다른 총열로 정의해 불일치 **3개**.

## VKS/VSK 동일 의미 표기(현재 2개)
- `6ab051dcb07a9b85e5577d0c Name/Description`의 현재 원본은 VKS, 프로필 기본 source는 VSK지만 `source_variants` 두 개에 현재 VKS 원문이 완전히 포함됩니다. `ClientLocaleModOverlay.Apply`가 같은 로케일 키의 정확한 원문 변형만 순차 일치시키는 코드 확인. 이 결과는 **정적 적용 가능성**이지 실제 서버 적용 성공이 아닙니다.
- 오래된 `bin/Debug/-1.0.0`의 VSSK 자료에는 VKS 총구제퇴기 2건 외에 VSK 소음기 3건 등 추가 차이가 존재하며, 현재 루트/`-1.0.1`에서는 원문이 VKS입니다. 게임에서 어떤 사본이 사용되는지 미확인. 구형 사본만을 근거로 새 variants를 늘리지 않습니다.

## SVCh/ORSIS 충돌 — 같은 ID, 다른 장비
- 아이템 ID `6aa1c6a6a10e3944e7f07fd8`는 `SVCH.json`에 SVCh 7.62×54R 450mm 총열, `ORSIS_127x99.json`에는 ORSIS 12.7 .50 BMG 24인치 총열로 동시에 기록되어 있습니다. 명칭/약칭/설명 **세 항목 모두 서로 다른 원문**입니다.
- 현행 프로필의 source/translation은 SVCh 기준입니다. **어느 WTT 등록 정의가 최종 아이템/로케일을 차지하는지는 미확인**이며 ORSIS의 값이 이기면 현재 3개 행은 원문 비교에 실패할 수 있습니다. 반대로 기존 번역을 ORSIS로 바꾸면 SVCh 경로가 손상될 수 있습니다.
- `source_variants`는 같은 의미에만, `source_alternatives`는 서로 다른 실제 구성이 같은 키에 존재한다는 **실서버 증거**가 필요하므로 임의 적용하지 않습니다. R005의 전체 SVCh 검토 및 원본 등록 경로 확인까지 보류합니다.

## B-4 언어별 기대 출력과 미검증 경계
- `kr`: Name은 한국어, Description은 `[실제 검증 영어 이름]`+한국어 본문+`(Russian Special Forces Pack)`; `kr-en`: Name에 자동 원문 병기, Description은 동일 표시; `en`: 영어 원문. ShortName은 현재 프로필의 번역·원문 유지 여부를 따름.
- 정적 시험은 정확한 키와 영어 원문 후보에 대한 로더 분기를 확인했습니다. 실제 서버 raw/en 로케일 스냅샷 및 SPT 게임 화면은 제공되지 않아 해당 최종값은 미확인입니다.
- `.NET` 실행기와 실제 SPT 서버가 없는 환경이므로 C# 빌드·인게임 검증 미실시. 정적 체크 통과를 전체 완료로 처리하지 않습니다.
