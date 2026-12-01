# Beretta 93R 1.1.3 — R002 검증·인계

## 1. 조사한 문제/원인
- `M93R Auto 9` 프리셋의 실제 한국어 표시 여부는 미확정: 원본 `RegisterPresetLocale()`이 영어 `LocaleTable.Global["en"]`의 bare ID에 `Auto 9`를 추가함. 한국어 표시 화면의 소비자를 검증할 런타임 자료는 없음.
- 피스키퍼의 완성무기·부품 판매 10개 구성 및 신형 광학장비 장착판 두 종류를 기존 93R R001 번역과 재대조. ID·가격·충성도/장착 슬롯 사이의 정적 불일치는 발견되지 않음.
- 원본 93R 신규 미번역 6개는 R001에서 이미 추가되었고, R002에 신규 확정 미번역이 없으므로 번역 데이터와 C# 코드 변경 **없음**.

## 2. 조사 범위
- 실제 사용자 제공 원본 1.1.3: `Metadata.cs`, `Mod.cs`, `TraderIntegration.cs`, `QuestIntegration.cs`, `PmcIntegration.cs`, `db/CustomItems/templates.json`, `db/presets.json`, `db/trader.json` 및 원작자 검증 스크립트·릴리스 기록. 8개 주요 원본 파일의 읽기 전용 사본은 `docs/reference-data/Beretta93R-1.1.3/R002/`.
- 애드온: `translations/93R Migration.json` 30행, `src/AddonBridge.cs`, `src/ClientLocaleModOverlay.cs`, `src/LocaleDisplayRules.cs` 및 버전 근거·지원 목록. 이전 R001 기록/검사 재확인.
- 유사 결함: 동일 `mod_scope`/장착판 두 종류, 10개 판매 구성 전수, 프리셋 2개 모두. 다른 모드에 영향을 미치는 공통 애드온 로더는 수정하지 않음.

## 3. 실제 변경
- `docs/tools/test_20261129_beretta93r_r002.py`: R002 원본 등록·거래·슬롯·번역 보존 검사 및 오류 주입 14건.
- `docs/records/work-history/Beretta93R-1.1.3/R002/`: 기준 baseline, 동일 inventory와 누적 handoff, 원본 경로·표시 감사와 검사 로그.
- `docs/reference-data/Beretta93R-1.1.3/R002/`: 코드·원본 JSON·출처 SHA-256 읽기 전용 자료.
- `translations/`, `src/`, `server-src/`, `build/`, `config-ui/`, `note/` 등 기존 런타임·공개 지원 문서는 **변경 없음**. 상인 원본 모드도 변경하지 않음.

## 4. 실행한 검사와 결과
| 테스트 | 결과 |
|---|---|
| Beretta R001 10종·30행 원문/번역 회귀 + 오류 주입 11종 | 통과 |
| Beretta R002 프리셋 2개·피스키퍼 10개 판매/18 인스턴스·장착 필터·기존 30행 | 통과 |
| R002 오류 주입 14종 | 14종 모두 거부 확인 |
| `build/validate_translations.py` | 161개 프로필 구조 검사 통과 |
| `build/verify_release.py source` | 통과 |
| `docs/tools/verify_workflow.py documents` | 통과 |
| upstream `validate_presets_mastery`,`validate_trader`,`validate_quest`,`validate_pmc`,`validate_lifecycle`,`validate_object_ids`,`validate_flea_default` | 7개 통과 |
| upstream `validate_core` | **실패**: 소스 ZIP에 자산 번들 파일이 없어 `bundle manifest/files differ` |
| upstream `validate_sight_release` | **실패**: 실행 환경 `UnityPy` 미설치 |
| schema 2 `handoff` (기존 원본 1,312 후보와 R001 누적 상태 포함) | 정합성 검사 통과(완료 인증 아님) |
| `handoff --require-complete` | **실패**, 1,371개 진단: 기존 미조사 후보와 단계 미완료 |
| 실제 C# 빌드 | **미실시**, `dotnet` SDK 실행 불가 |
| 실제 SPT 4.1.6 서버·클라이언트 인게임 번역 / 피스키퍼 판매·부품 장착 | **미실시**, 실행 환경 미제공 |

## 5. 보류 및 다음 판단 근거
- 프리셋 ID `65f6ebe432bcdc33bef6bc13`가 실제 `kr`/`kr-en` 최종 로케일에 존재하는지와 어느 화면에서 소비되는지 미확인. 단순히 원본 영어 transformer가 있다는 사실만으로 한글화 연결을 완료 처리하지 않음.
- `M93R Stock`은 아이템 ShortName과 프리셋 이름에서 서로 다른 원본이므로 같은 문구로 자동 매핑하면 안 됨.
- 상인 가격·필터·프리셋 JSON을 수정하지 않았으므로 **원본 동작을 손상할 코드 변경은 수행하지 않았지만**, 게임 실행 정상 여부는 여전히 미검증.
- 기존 R001에 이미 남아 있던 1,306개 blocked 후보/원본 file review와 각 단계의 pending을 유지. 엄격 검사 실패를 숨기지 않음.
- `mod_version`·버전 관리 대장·CSV·지원 목록은 R001의 원본 버전 1.1.3에서 변동 없으므로 그대로 보존; `note/update.md`는 현재 v1.0.7 출시 전 개발 기록을 추가하지 않음.

## 6. 전달물
- 기존 R001 누적 소스 전체를 보존한 R002 **누적 소스 ZIP**, 설치용 바이너리 아님.
- 기존 파일 수/추가 자료 수 및 ZIP 무결성은 압축 직후 별도 검증. 미실시 게임 검증을 수행했다고 표시하지 않음.
