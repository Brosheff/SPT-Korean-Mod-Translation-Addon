# Russian SF Pack 2.0.2 — R006 원본 공급·사용자 출력 경로 및 구현 명세

## A. 기준 및 실제 파일 조사

- 누적 입력: 사용자가 제공한 `SPT-Korean-Mod-Translation-Addon-v1.0.7-Russian-SF-Pack-2.0.2-R005-Source.zip`; 별도 원본: `Russian-SF-Pack-2.0.2.zip`.
- 진입 지침: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`의 원본 조사·2-4·2-5·3절, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`. 현재 docs 안의 지침이 우선입니다.
- 서버 GUID `com.wtt.russiansfpack` (원본 `RussianSFPack.cs`), 런타임 모드 프로필 `mod_628a0eba3644` (`translations/Russian Special Forces Pack.json`); 현행 `mod_version=2.0.2`/SPT 타깃 4.1.6은 변경하지 않습니다. 원본 `csproj`의 Version 1.0.1과 선언 SPT `~4.0.13` 및 WTT CommonLib `~2.0.24`는 모드 릴리스 2.0.2와 다른 자료입니다. 로컬 4.1.6 서버와의 실행 호환성은 확인하지 못했습니다.
- 이번 원본 범위: `Resources/db/CustomItems/VEPR12.json` 23종 69필드, `Attachments/Rails.json` 2종 6필드, `Attachments/handguards.json` 2종 6필드; 합계 27종/81개 `locales.en.name`, `shortName`, `description` 필드. Debug `-1.0.0`, `-1.0.1`은 별도 빌드 사본이며 이번 27종의 추가 아이템으로 합산하지 않습니다. 실제 배포에서 어느 사본이 선택되는지는 미확인입니다.

## B-0 / B-2. 등록→공급→로케일 소비자와 변경 위치

| 출력 후보 ID | 원본 등록·데이터 | 출력 경계와 애드온 소비자 | R006 편집 명세·보존 기능 |
|---|---|---|---|
| RSF-R006-ITEM | `RussianSFPack.OnLoad()` → `WTTServerCommonLib.CustomItemServiceExtended.CreateCustomItems(assembly)` → `Resources/db/CustomItems/VEPR12.json`의 23개 바깥 item ID와 `locales.en` 세 필드 | WTT 등록된 SPT 아이템 로케일 키 `<ID> Name/ShortName/Description` → 부모 `MergeGlobal` → `src/AddonBridge.cs` `AfterMerge`의 `overlay.Apply(__0, raw, result, count, english)` → `src/ClientLocaleModOverlay.cs` `Apply` 원문 가드/`LocaleDisplayRules.Select` | 기존 `translations/Russian Special Forces Pack.json`의 69행을 재사용. VEPR-12 설명 3개에서 영문 광고문구의 진술 의미만 `translation` 수정. 등록 코드·이벤트·숫자·내부 ID/장착 가능 여부/상점 어소트 변경 금지. |
| RSF-R006-RAIL | 같은 `CreateCustomItems(assembly)` → `Attachments/Rails.json` 2종, ID·세 원문 | 동일 locale 등록 → 기존 `ClientLocaleModOverlay` | 6행 원문/번역 의미 검수, 파일 수정 없음. Basis 인터페이스 이름과 B-2/B-2U 모델 식별자 보존. |
| RSF-R006-HG | 같은 `CreateCustomItems(assembly)` → `Attachments/handguards.json` 2종, ID·세 원문 | 동일 locale 등록 → 기존 `ClientLocaleModOverlay` | 6행 원문/번역 의미 검수, 파일 수정 없음. AKS-74U/D16T 및 AR-15/Joker-2/1.35인치 등 보존. |

실제 원본 메서드 전체 호출 흐름: `RussianSFPack.OnLoad()`는 `CreateCustomItems`, `CreateCustomAssortSchemes`, `EcoQuestHelper.ModifyQuests()`를 순서대로 호출합니다. 첫 함수가 item JSON을 WTT에 전달합니다. 상점 판매와 퀘스트 조건 수정은 UI 텍스트 생성 경로가 아니라 데이터/조건 변경 경로이며 R007에서 재확인합니다. 원본 소스에는 자체 BepInEx/F12 설정 UI나 자체 클라이언트 텍스트 훅이 확인되지 않았습니다. 내부 식별자 `itemTplToClone`, `newName`, `_id` 등은 Name/ShortName/Description으로 가정하지 않습니다. 포함된 DLL의 실제 실행 결과와 외부 WTT 2.0.24 등록 내부 구현은 현장 소스가 없으므로 미확인입니다.

- 현재 글로벌 로케일 등록의 정확한 애드온 코드: `src/AddonBridge.cs`에서 `AfterMerge`가 `overlay.Apply`를 호출하고 `src/ClientLocaleModOverlay.cs`의 `presentInRaw`가 원시 키 원문과 일치 여부를 검사합니다. `LocaleDisplayRules.Select`는 `kr`/`kr-en` 표시 구조를 처리합니다. 이 경로에는 R006용 새 훅·콜백·구독·해제가 필요하지 않으며 게임의 언어 변경 과정은 실제 실행 검증이 남아 있습니다.
- 현행 JSON에 있는 81개 key와 해당 81개 원문 `source`가 제공된 현재 원본의 `locales.en`과 일치함을 대조했습니다. 단, 최종 WTT 서버가 해당 값으로 등록했는지, 다른 모드의 한국어가 선택되는지, 실제 장비 창이 해당 키를 조회하는지는 미확인입니다.

## B-1. 복수 공급원·후처리·원본 내용 불일치

- 이번 3개 원본 파일 27개 ID는 서로 중복하지 않으며 다른 현행 CustomItems 파일에도 같은 ID가 나타나지 않았습니다. 별개로 기존 R003/R005의 `6aa1c6a6a10e3944e7f07fd8` SVCh/ORSIS 총열 충돌 3개 키는 계속 보류합니다. 동일한 의미가 아니므로 `source_variants` 또는 `source_alternatives`를 런타임 증거 없이 생성하지 않습니다.
- VEPR-12 원본의 일부 부품 설명에는 `VPO-205 rifle`이라고 되어 있으나 같은 파일의 무기 본체와 다른 문장에는 `shotgun`이라고 되어 있습니다. 기존 한국어는 VPO-205의 실제 장비 분류에 따라 `산탄총`으로 서술했습니다. **원본의 내부 명칭 불일치를 신규 번역 확정 오류로 단정하지 않았으며** 원본 `source`를 변경하지 않습니다. 게임 무기 분류와 등록값 확인 전까지 이 차이 자체는 출처 이슈로 기록합니다.
- 원본 `VEPR12.json`의 Dissident Arms MOD2 M-LOK, MOD2 KeyMod, MOD1 관형 총열덮개 3건은 매우 유사한 광고 문장을 공유하며, `the longest and highest quality Vepr 12 handguard on the market`라고 직접 주장합니다. 기존 번역은 `가장 길고 높은 품질을 지향합니다`라고 완곡하게 바뀌어, 원문이 제품에 대해 단정한 진술을 희망·추구의 의미로 변경했습니다. 세 항목의 **Description `translation`만** `시판되는 Vepr-12 총열덮개 가운데 가장 길고 품질이 가장 뛰어난 제품입니다.`로 변경했습니다. 이는 원본의 주장에 대한 번역이며 제품 품질을 독립적으로 검증한 사실이 아닙니다.
- VEPR-12의 B-20+B-19 설명, AKS-74U B-11의 `foregrip` 표현과 AR-15 Joker-2의 `11,2` 소수점은 원문 그대로 별도 대조했습니다. 원본의 표기·부품 분류 차이를 애드온이 무단 수정하지 않았으며 Joker-2 `11,2 inch`는 단위를 보존한 `11.2인치`로 번역했습니다.

## B-3. 후보 공급원·출력 경로 별도 조사와 차집합

1. **공급원 기준:** 위 3개 CustomItems JSON의 27개 item ID에서 언어별 `locales.en.name/shortName/description` 81개 고정 필드를 목록화했습니다. 각 항목의 모델·탄종·부품 분류·수치·영문 보존 약칭과 현재 번역문을 사람이 대조했습니다. `02-item-field-review.csv`는 후보 ID/원본 JSON pointer/기존 프로필 pointer를 보존하며, `03-manual-meaning-review.md`는 아이템별 세 필드 및 해석 메모를 남깁니다.
2. **출력 기능 기준:** 원본의 `IOnLoad.OnLoad`에서 서비스별 등록 결과를 역추적했습니다. `CreateCustomItems`로 신규 아이템 템플릿/로케일을 등록하고, 다른 두 함수가 상인 판매 및 기존 퀘스트 조건에 개입합니다. 이번 회차 문자열은 모두 하나의 아이템 locale 소비 경로(키 구조의 3개 필드)로 분류했습니다. 이번 3개 JSON에 자체 화면의 버튼·대사·오류 문자열이나 별도 F12 소비 함수는 없습니다. 최종 렌더링/서버 locale은 WTT와 SPT 실행 자료 부재로 미확인입니다.
3. **교차 결과:** 81/81 원본 필드에 애드온 행과 공용 locale 소비자에 이르는 정적 매핑이 있으며, 공급원에만 있고 프로필에 없는 **확인된 locale 필드 0개**입니다. 프로필의 다른 285행은 R001~R005/후속 범위이며 이번 후보가 아닙니다. 모드 전체 21,149개 보수적 문자열 추출 후보에는 내부 ID/빌드 데이터/DLL 등이 섞여 있고, 이번 회차의 81개를 제외한 미분류 대상을 번역 누락이라고 해석하지 않습니다.
4. **미확인 경계:** WTT CommonLib 설치본 구현·SPT 4.1.6 서버 최종 locale·장비 화면의 실제 원문/한국어, 레일/총열덮개 장착 가능 여부, 판매 및 퀘스트 조건은 실행 검증하지 않았습니다. 이전 회차의 보류 후보 및 원본 미해석 경계를 조용히 완료 처리하지 않았습니다.

## B-4. 언어별 출력 규칙·원본 기능 보존

- R006의 원본 샘플 `Zenit B-2U rail` → 한국어 Name=`제니트 B-2U 레일`; `kr-en` Name=`제니트 B-2U 레일\n(Zenit B-2U rail)`; `en` Name=`Zenit B-2U rail`. 한국어 Description은 기존 `LocaleDisplayRules.Select`의 아이템 설명 규칙에 따라 `[Zenit B-2U rail]` 머리말, 한국어 본문, `(Russian Special Forces Pack)` 출처를 렌더링할 **예상 규칙**이고, 게임에서 관찰된 출력이 아닙니다.
- 아이템 `ShortName`이 모델/장비 코드면 필요에 따라 원문 유지합니다. 이번 27종 중 22개 ShortName이 원문 유지 상태입니다. 다른 이름/설명 54필드 및 변환된 ShortName 5필드에서 모델명·색상·구경·장탄수·존댓말·엠락/키모드·피카티니 등 현행 Prompt를 확인했습니다. `translation`에 원문 병기, 모드명 또는 설명 머리말을 수동 삽입하지 않았습니다.
- 원본 총기·부품 ID, `itemTplToClone`, SPT 퀘스트와 상인 어소트, 레일 장착·슬롯·판매가, 게임 코드/애드온 로더는 수정하지 않았습니다. 이로써 **변경으로 인한 코드 구조 영향은 없음**을 확인했지만, 인게임 장착·판매·퀘스트·언어 전환이 정상이라는 실행 증거는 없습니다.

## R006 수정·검사 경계

실제 수정 런타임 파일은 `translations/Russian Special Forces Pack.json` 하나이며 Description `translation` 3건을 변경했습니다. R001~R005의 역사 기록과 공급원 원본은 수정하지 않습니다. 이전 회귀 도구 R004/R005가 전체 366개 프로필의 해시를 고정하여 후속 수정도 실패로 처리하므로, 두 검사기의 보호 범위를 각각 R004 비대상 362개·R005 대상 60개로 명확히 조정하고, R006에서 **나머지 363개 완전 보존과 이번 3개 정확한 번역값**을 별도 강제합니다. 의미·출력 실제 검증과 독립된 정적 검사임을 유지합니다.
