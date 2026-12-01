# Hideout Posters 0.5.22 — R001 조사·수정·인계

## B-0. 적용 범위 및 실제 파일

- **애드온 기준:** 사용자 제공 Beretta 93R 1.1.3 R002 누적 ZIP (수정 전 protected baseline을 `baseline.json`으로 생성).
- **실제 원본:** 사용자 제공 `HideoutPosters-0.5.22.zip`의 `Mod.cs`, `HideoutPostersClient.cs`, 이미지 파일 및 README. 원본은 수정하지 않음.
- **모드 식별:** `Mod.cs`의 `ModMetadata.ModGuid = praedlab.hideoutposters`, `Version = 0.5.22`, `SptVersion = ~4.1.0`. 실제 SPT 4.1.6 실행 호환성은 테스트하지 않음.
- **새 데이터:** `translations/Hideout Posters.json` 1개, `locale` 채널의 5종 × 3개 = 15행. 기존 코드·다른 번역·원본 이미지를 수정하지 않음.
- **작업 자료:** 이 폴더와 `docs/tools/test_20261129_hideoutposters_r001.py`. 공개 모드 지원 목록은 `build/build_supported_mods.py`로 갱신. `note/update.md`는 출시 전 작업 단계라 그대로 유지.

## B-1. 원본 기능과 언어 흐름

`Mod.cs::HideoutPostersMod.OnLoadAsync`는 `BepInEx/config/HideoutPosters` 바로 아래의 이미지 파일(.png/.jpg/.jpeg/.gif)을 읽고 확장자를 뺀 파일명을 정렬합니다. `known_posters.txt`의 기존 목록과 병합한 다음 `Create`를 호출합니다. `IdFor(stem, '1')`은 소문자 파일명(확장자 제외)의 UTF-8 MD5 앞 14자리 앞에 `6a1b0c0de1` 접두사를 붙여 템플릿 ID를 생성합니다. `Pretty(stem)`은 `_`, `-`를 공백으로 바꾸고 첫 글자를 대문자로 바꿉니다. `Create(id, internalName, name)`은 영어 `LocaleDetails`를 다음과 같이 생성합니다: `Name=name`; `ShortName=name.Length>12?name.Substring(0,12):name`; `Description="A poster for your hideout: " + name + "."`. `CustomItemService.CreateItemFromClone()`에 전달하며 이후 래그맨 판매·장착 슬롯 필터·컬렉션 조건을 설정합니다. **번역은 이 ID나 값·장착/구매 로직을 건드리지 않습니다.**

`Mod.cs`는 항상 역호환 `LegacyPosterId = 6a1b0c0de0000000000a0001`을 별도로 생성하고 `current[0]`가 있으면 첫 이미지 이름으로 만듭니다. 따라서 **legacy ID 자체는 특정 그림의 고정 ID가 아닙니다.** 보고서에서는 `Hideout rules`가 수집됐지만, 첫 파일이 바뀌면 영어 원문도 바뀝니다. 이번 규칙은 수집된 원문이 일치할 때만 번역되도록 설정했습니다.

클라이언트 `HideoutPostersClient.cs`는 이미지 하위 폴더까지 재귀적으로 조회하는 반면 서버는 위 폴더의 직계 이미지 파일만 읽습니다. 설치본의 이미지 배치가 다르면 사용 가능한 포스터 집합과 표시가 달라질 수 있습니다. 이 차이를 번역 패치로 해결하려 하지 않습니다.

## B-3. 원문 공급 / 표시 소비자 / 대조 근거

- 원문 생성: `Mod.cs`의 `IdFor`, `Pretty`, `OnLoadAsync`, `Create` 함수; `LocaleDetails`의 `en` 정의.
- **독립 실서버 후보 증거:** 사용자 제공 `kr.json`과 `kr-en.json`의 `unregistered_server_item_candidates`에서 5개 고유 ID × `Name`, `ShortName`, `Description` = 15개 키. 두 보고서는 모든 키·원문에 일치. 단지 미등록 후보로 표시된 것이므로 인게임 미번역 **확정** 판정이 아님.
- 원본 이미지 ID 검증: `Hideout rules`, `Keep the generator running`, `Lost dog`, `Steel Winter` 각각 실제 파일명으로 MD5 ID 4개 재계산; `legacy` 한 개는 소스 상수 그대로 대조.
- 적용 경로: `src/AddonBridge.cs`가 게임 병합 원문을 `ClientLocaleModOverlay.Apply`로 전달. `src/ClientLocaleModOverlay.cs`가 실제 키 및 `source` 값을 검증하고, 일치할 때 `LocaleDisplayRules.Select`를 호출합니다. 다른 번역이 먼저 적용되어 있다면 보존합니다.
- 표시 유형: `Name`=`item_name`, `Description`=`item_description`, `ShortName`=기본. **영어 이름 머리말, 원문 이름 병기와 모드 출처 표기는 `LocaleDisplayRules.Select`에서 자동 처리하며 `translation`에 삽입하지 않습니다.**
- **아직 미검증:** SPT 서버 `CustomItemService` 실제 등록, 클라이언트 영어 payload/한국어 로케일 병합값, 인게임 포스터 제목·설명·의도한 도안, F12/독립 UI, 실제 빌드.

## B-4. 15행 번역 정책 및 구별

| 포스터 (ID 접미) | Name | ShortName | Description 의미 |
|---|---|---|---|
| legacy `a0001` | 은신처 규칙 | 은신처 규칙 | 은신처에 장식하는 '은신처 규칙' 포스터 |
| `b8254` | 은신처 규칙 | 은신처 규칙 | 동일한 별개 일반 포스터 |
| `7d757` | 발전기를 계속 가동하라 | 발전기 가동 | 발전기 가동 안내 포스터 |
| `c4f3` | 실종된 개 | 실종된 개 | 실종 안내 포스터 |
| `8dca9` | 강철의 겨울 | 강철의 겨울 | Steel Winter 포스터 |

본 문서의 의미 설명은 원본 이름·일반 설명에 대한 검수 메모이며 그림 도안 내용의 별도 번역을 의미하지 않습니다. `R001-translations-15.json`에 모든 원문과 번역·ID를 항목별 보존합니다.

**동적 사용자 포스터:** 임의 이미지 파일명은 새 ID·이름·설명을 매번 생성하므로 이 15행으로 모든 신규 사용자 이미지를 지원할 수 없습니다. 임의 파일명을 강제로 한글화하거나 표준 영문 단어처럼 추측 치환하면 잘못된 제목이 됩니다. 향후 지원 방식은 *해당 모드의 ID 접두사 + 실제 서버 원문 패턴 + 동일 stem과 ID의 계산 일치*로 한정해 설명의 공통 틀만 한국어로 바꾸고 사용자 파일명은 원형 그대로 유지하는 방식으로 설계할 수 있습니다. 구체적인 동적 데이터 연결/모드 병합 가드/한국어와 한영병기 처리/재생성 후 번역 적용은 실게임과 로더 시험이 필요하여 **R001에서는 구현하지 않았습니다.** 장식용 기본 이미지의 파일명도 기존 서버 로케일 원문이 관측되지 않은 것은 임의 번역하지 않습니다.

## 다음 회차 및 검증 한계

- **R002:** F12 `Config.Bind` 38개 설정과 언어·선택지 표시를 별도 분석/적용. 원본 저장 값·단축키 유지.
- **R003:** 자체 포스터 배치·편집 HUD·툴팁·상태 문구 출력 및 갱신 경로.
- **R004:** Range Day `rd_ko.txt`, 보상 우편 및 임베디드 리소스, F12 언어 선택.
- **R005:** 전체 코드 재감사·회귀·가능한 .NET 빌드/게임 검증.
- 이번 R001은 고정 포스터 15키의 데이터 적용에만 한정한 **부분 회차**입니다. 다른 출력 후보 inventory를 무시/삭제하지 않았으며, 전체 완료 증거를 꾸미지 않습니다. UI·F12·서버 메시지의 미번역 후보가 남아 있으므로 엄격한 인계 완료 검사는 통과해서는 안 됩니다.
