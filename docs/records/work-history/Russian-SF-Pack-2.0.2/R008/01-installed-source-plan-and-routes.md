# R008 — 사용자 설치본 기준 분석·작업 계획 (번역 작성 전)

## A. 현재 요청·원본·차이
- 최신 애드온: R007 누적 ZIP `SPT-Korean-Mod-Translation-Addon-v1.0.7-Russian-SF-Pack-2.0.2-R007-Source.zip`. 기준 번역 프로필은 `translations/Russian Special Forces Pack.json`; 기존 366행 보존.
- 사용자 사용 중 설치본: `Russian-SF-Pack_4.1.zip`의 `SPT_Runtime/user/mods/Russian-SF-Pack/`. `db/CustomItems/*.json` 18개 파일, 127개 서로 다른 아이템, Name/ShortName/Description 381개 원문. 런타임 DLL 있음; C# 원본은 동봉되지 않음.
- 개발자 소스 ZIP `Russian-SF-Pack-2.0.2.zip`은 이전 버전 구성의 일부 코드와 아이템 JSON을 포함해, 설치본의 `Zenitco_bullpup_AKM.json`이 없음. 비교 기계 목록 `upstream-diff.json`은 변경 후보일 뿐 검수 결과가 아님.
- 사용자 실제 스크린샷: AKM Zenitco Gen.4 Bullpup 아이템의 Name/Description 영어 표시. 사용자 제공 서버 진단 `kr.json`·`kr-en.json`에서 AKM 계열 4개 ID의 미등록 번역 후보 확인. 보고서는 병합 시점 관찰값이며 최종 UI 모두를 입증하지 않음.
- 설치본에서 동일 ID 중복 정의 0. 종전 ORSIS 24인치 총열은 `6aa1c6a6a10e3944e7f07fd8`를 공유했으나 설치본에선 `6ac3ca10ed92b51f69b6b97b`로 고침. 기존 SVCh의 ID·번역을 보존.
- DLL WTT CommonLib 이용 여부/메서드 구현은 이전 개발자 소스 `RussianSFPack.OnLoad`에서 `CreateCustomItems(assembly)` 호출을 확인. 실제 설치본 DLL은 코드 소스를 동봉하지 않아 동일 호출 세부 및 실제 서버 등록 순서는 별도 런타임 증거 필요. 데이터 표시는 WTT 아이템 정의의 `locales.en.{name,shortName,description}`이며 실제 서버 진단이 4개 새 AKM 계열 ID의 키 존재를 뒷받침함.

## B-0. 기능별 편집 명세
| 기능/원본 공급 | 실제 표시·소비 경로와 확인 수준 | 애드온 조회·편집 위치 | 비변경 사항/시험 |
|---|---|---|---|
| 설치본 `db/CustomItems/Zenitco_bullpup_AKM.json`의 4 ID × en name/shortName/description | WTT `CreateCustomItems`의 `<ID> Name/ShortName/Description` 생성 방식은 문서·구형 원본의 호출로 정적 확인. 병합된 4개 ID는 사용자 `kr` 진단·화면으로 별도 확인. 마지막 UI 표시 경계는 게임 실행 미검증 | `src/AddonBridge.AfterMerge` → `src/ClientLocaleModOverlay.Apply` → `src/LocaleDisplayRules.Select`. 기존 `translations/Russian Special Forces Pack.json`의 `channels.locale`에 12행 추가만 필요, C# 등록/콜백/해제는 기존 로더 재사용 | 모드 원본/DLL/게임 ID/가격/슬롯/상인·퀘스트 조건 유지. 한국어 이름·원문 이름 병기·설명 머리말, 다른 언어 유지, 기존 다른 번역 보호 |
| 설치본 `db/CustomItems/ORSIS_127x99.json`의 새 ORSIS 24인치 총열 ID | 동일 WTT 아이템 등록·글로벌 로케일 조회 경로는 정적 추론. 이전 R007 소스의 동일 필드 내용과 일치하나 ID는 설치본 기준으로 새 값 | 동일 locale 프로필에 3행. 이전 SVCh ID 관련 행·원문을 변경하지 않음 | `6ac3ca10ed92b51f69b6b97b`의 Name/ShortName/Description만 추가. 중복 ID 부재·SVCh 유지·트레이더 및 프리셋 참조 정적 확인 |
| 기존 판매/퀘스트/물리 모델/번들 | 설치본 `db/CustomAssortSchemes/prapor_assort.json`, JSON `overrideProperties`·`bundles.json`. C# 최신 DLL 실제 동작은 미검증 | 번역 대상 신규 로케일 문자열 없음. 이번 회차 변경 불필요 | 원본 아이템/전투·상인 로직 및 원본 DLL 무수정 |

## B-1·B-2. 공급원→로더 / 같은 키의 복수 공급원
- WTT CommonLib 서비스는 구형 개발자 소스에서 `CreateCustomItems(assembly)`를 호출함을 확인. 설치본 `db/CustomItems`의 `locales.en`이 현재 직접 제공된 원문 증거임. 실제 설치본 DLL 함수 본문·WTT 내부 서비스 구현은 제공 자료로 직접 재현하지 못했으므로 **인게임 등록 호출 자체는 미확인**.
- 새 ID 5개는 기존 locale 번역 프로필에 키 없음. 사용자 진단에서 4개 AKM 계열 ID가 미등록 후보로 확인되고 화면에서 AKM Name/Description 영어 표시. ORSIS 신규 ID의 실제 병합 원문은 캡처가 없어 정적 예상값으로만 기록.
- 기존 366행의 `source`는 설치본 `en` 값 또는 이미 근거 있는 `source_variants`와 일치; 신규/변경 원문 충돌은 0. 같은 키의 복수 공급원은 설치본 내에 나타나지 않았으나 다른 설치 모드의 후처리는 미확인.
- 실제 소스 비교 자료: `upstream-diff.json`, `docs/reference-data/Russian-SF-Pack-2.0.2/R008/db/` 원본 사본, 사용자의 진단 파일 (`kr.json`, `kr-en.json`).

## B-3. 독립 출력 조사와 공급 후보 차집합
- **공급원 출발:** 설치본의 `db/CustomItems` 18개 데이터 JSON 모두 별도 추출 → 고유 item ID 127종·en 문자열 381개. `db/CustomAssortSchemes`는 아이템 참조·가격·레벨/프리셋, `bundles.json`은 에셋 경로, `Russian-SF-Pack.dll`은 런타임 로직으로 구분. 데이터 안에 고유 UI·NPC 대사·퀘스트 문구 JSON 없음.
- **출력 출발:** 기존 개발자 C#의 `RussianSFPack.OnLoad → CreateCustomItems/CustomAssortSchemes/EcoQuestHelper` 진입점, 설치본 데이터의 `locales`, 판매 Assort 및 사용자 실제 AKM 검사 화면을 독립 단서로 조사. 아이템 Name/ShortName/Description 글로벌 로케일 화면, 판매 목록의 아이템 이름, 퀘스트 ID 조건의 바닐라 목표 화면으로 기능 분류. DLL 런타임 자체가 직접 텍스트를 그리는지는 확인 불가.
- **대조:** 설치본의 `en` 필드 381개 중 기존 프로필에 연결된 366개, 추가 번역 필요 15개(5 ID). 누락 15개는 정확한 en 키·값과 연결. 출력 전용 미확인 경계: 현재 설치본 DLL/WTT 서비스 내부, 다른 모드의 후처리, 실제 인게임 로딩·영어 모드·UI 표시.

## B-4. 작업 전에 확정한 번역·표시 규칙
- `docs/prompts/translate_prompt.txt`: 총기·부품 Name 번역, ShortName의 제조사·일반명사 구분, Description 존칭체, 제조사 음차(맥풀, 칼라시니코프, 제니트코/제니트), 가늠자·총구제퇴기·총열, 고유 약어/탄종/BEAR 보존, Gen.4의 세대 표시.
- `docs/TRANSLATION_FORMAT.md`: 각 실제 ID의 Name/ShortName/Description 3키. Name=`item_name`, Description=`item_description`, ShortName=`default`. `source` 원문 그대로, 한국어 두 모드에서 설명의 `[원문 이름]` 및 `(Russian Special Forces Pack)`은 **로더가 자동 생성**; 직접 본문에 넣지 않음. 한영병기 Name의 영어 원문 줄바꿈은 자동, 영어 모드엔 원문.
- `src/ClientLocaleModOverlay.cs`: 병합 결과가 이미 다른 한국어일 때 보존, 실제 source exact/장식 매칭이 아니면 미적용. 새 아이템에도 같은 로더 정책 유지.

## C. 회차 구분·목표
- R008 범위: 설치본 차이의 5종/15필드 번역, 전체 127종/381원문 역대조, 동일 ID 중복·상인/프리셋 참조 정적 검사, 문서·버전 근거 업데이트, 기존 366행 회귀 보존.
- 구조 변경: runtime/원본 모드 불변, 번역 데이터만 증분 수정. 이전 R007의 정적 검사들이 366행 고정이라 최신 프로필과 함께 돌릴 수 있도록 과거 상태의 고정 스냅샷을 대상으로 재기준화하되 역대조는 R008 새 검사에서 수행.
- 미확인: 최신 DLL 실제 함수 본문, WTT/SPT 4.1.6 서버 설치·컴파일·게임 렌더링, 한국어/한영병기/영어 전환.
