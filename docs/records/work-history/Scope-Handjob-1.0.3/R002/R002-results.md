# Scope Handjob 1.0.3 — R002 역감사 및 정적 회귀 결과

## 1. 기준 및 조사 범위

- R001 누적 소스 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Scope-Handjob-1.0.3-R001-Source.zip`.
- 독립 제공 원본: `Scope-Handjob-1.0.3.zip`, SHA-256 `3505b5394aefd8dbd3758ea648561a3f11611e6ad8adfa438954966453301c64`.
- 원본 ZIP 내부 전체 23개 파일, 그중 C# 16개, `poses.json` 1개, 기타 6개를 감사. 파일 경로·해시·구성·후속 사용 경로는 `R002-file-audit.csv`에 기록.
- 문자열 후보 1,103개는 원본 ZIP의 `inventory.json` 재추출과 R001 inventory의 전건 일치로 범위를 검증. 개별 문자열 및 분류 이유는 `R002-candidate-audit.csv`에 작성. 이 개수는 게임 표시 문구 수가 아니다.
- 현행 docs 진입점 및 절차·검증 규칙은 `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`.

## 2. 발견한 문제와 원인 분석

1. **R001 인계 상태:** 1,103개 후보는 R001 단계에서 보류·미분류 상태였으므로 R001의 F12 검증 통과만으로 전체 문자열 역감사 완료라고 볼 수 없었다. 원인은 서로 다른 생성 경로의 문자열을 단순 추출 건수만으로 판단할 수 없는 데 있다. R002에서 23개 파일과 사용처를 파일별로 구분하고 전 후보에 근거를 부착했다.
2. **번역 누락 판정:** 원본의 직접 게임 표시 문자열 공급원은 `Settings.Bind`의 F12 고정 설정 16개·분류 4개다. 이들은 R001 전용 `config-ui/scopehandjob.spt416.json`에 연결되어 있었다. 새로 확정된 사용자 화면의 독립 출력 경로와 새 번역 대상은 정적 소스 조사에서 발견되지 않았다.
3. **설명 생성식:** 16개 F12 설명 중 8개는 단일 C# 문자열이고, 나머지는 여러 문자열 조각 또는 숫자 상수의 결합식이다. 조각 21개를 독립 미번역 항목으로 오판하지 않고, **조립된 최종 영어 설명 16개 전부**를 `docs/tools/test_scope_handjob_103_r001.py`에서 원본 코드로 재구성해 R001 프로필과 대조했다. `Lens Cover Speed`의 `2.5`, `Shake Strength`의 `1`은 실제 게임 문화권에 따라 `float.ToString()`이 다르게 나올 가능성은 남는다.
4. **동작용 문자열:** `poses.json`에서 추출된 874개 값은 43개 저장 자세의 조준경/파츠/뼈/회전 관련 데이터다. 이 값을 번역하면 내부 키·메시·본 이름 조회 및 enum 해석을 훼손할 수 있다. 그 외 리터럴은 플러그인 메타데이터, 진단 로그, Reflection, Harmony 대상, Unity 파츠 선택·키 식별에 이용된다. 개별 판단 근거는 CSV에 있다.

## 3. 분류 집계

| 분류 | 원본 추출 발생 위치 | 판정 |
|---|---:|---|
| F12 이름 리터럴 | 16 | R001 번역 연결 |
| F12 단일 완성 설명 리터럴 | 8 | R001 번역 연결 |
| F12 분류 리터럴 | 4 | R001 번역 연결 |
| F12 설명 결합 조각 | 21 | 별도 대상 아님, 완성 설명 16개 R001에서 검증 |
| `poses.json` 손 자세 관련 값 | 874 | 기능상 비번역 대상 |
| 그 외 진단·키·리플렉션 등 | 180 | 사용자 UI 소비 경로 없는 비번역 대상 |
| **총계** | **1,103** | 번역 연결 28 / 비대상 1,075 |

위의 *28건*은 완성된 번역 UI 행 수가 아니라 원본에서 별도 리터럴로 검출된 발생 위치 수이다. 실제 등록된 F12 번역은 R001의 **설정명 16개, 완성 설명 16개, 분류 4개**이며 숫자와 붙인 설명 조각까지 포함한다.

## 4. 실제 변경 파일·기존 기능 보존

- 기존 `src/`, `server-src/`, `build/`, `config-ui/`, `translations/`, 기타 번역 데이터와 빌드 입력은 **R001 누적 소스에서 수정하지 않았다**. 모드 원본의 DLL·C#·손 자세 데이터도 변경하지 않았다.
- 신규 파일은 모두 `docs` 내부: `docs/records/work-history/Scope-Handjob-1.0.3/R002/`의 `baseline.json`, `inventory.json`, `handoff.json`, `R002-output-routes.md`, `R002-candidate-audit.csv`, `R002-file-audit.csv`, 이 결과 보고서 및 `docs/tools/test_scope_handjob_103_r002.py`.
- 지원 모드 목록·버전 대장·업데이트 노트는 신규 지원 또는 번역 변경이 없으므로 수정하지 않았다.
- 코드가 바뀌지 않았다는 정적 해시 비교는 가능하나, 기존 기능의 실제 게임상 정상 작동과 호환성까지 검증한 것은 아니다.

## 5. 실행한 정적 검사와 결과

- `python -B docs/tools/test_scope_handjob_103_r001.py --original /mnt/data/Scope-Handjob-1.0.3.zip`: 통과. 원본 `Settings.Bind` 16행, 완성 설명, 4분류, 숫자와 한글 설명, 근거·버전 대조.
- `python -B docs/tools/test_scope_handjob_103_r002.py --original /mnt/data/Scope-Handjob-1.0.3.zip`: 통과. 원본 ZIP 23개 파일, 1,103 후보, 28/1,075 분류, 874 포즈 값, 독립 원본 재추출, 기존 보호 파일 해시, R001 회귀 및 인계 엄격 검사.
- `python -B docs/tools/verify_workflow.py handoff --original ... --inventory .../R002/inventory.json --manifest .../R002/handoff.json --require-complete`: 통과. 이는 정적 증거의 구조·무결성 검사일 뿐 빌드·실행·사람의 의미 검수를 증명하지 않는다.
- `python -B build/validate_translations.py`: 통과.
- `python -B build/verify_release.py source`: 통과, `OK: runtime source/F12 checks`는 도구의 **검사 이름**이며 실제 SPT 런타임을 실행한 것이 아니다.
- `python -B docs/tools/verify_workflow.py documents`: 통과.
- `python -B docs/tools/test_improved_tab_r001.py`, `test_improved_tab_r002.py`, `test_improved_tab_r003.py` (각 원본 ZIP `--original`): 모두 정적 검사 통과.

## 6. 미실시 검증·남은 문제

- **실제 C# 컴파일/실행:** 해당 환경에 `dotnet` SDK와 SPT 게임·참조 DLL이 없으므로 미실시. `build/RuntimeContracts`의 C# 실행도 이번 작업에서 하지 않았다.
- **SPT 게임·F12 화면:** ConfigurationManager 실제 UI, `kr`/`kr-en`/`en` 전환, 활성화/비활성화, 조준경 동작·손 IK·다른 모드와의 조합은 미검증.
- **동적 영어 설명의 문화권별 원문:** 숫자 `2.5`/`1` 표기가 실제 영어 원문과 달라질 경우 F12 설명 번역이 적용되지 않을 수 있다. 게임 입력 또는 런타임 로그가 없는 상태에서 위험한 광역 원문 완화·강제 치환은 하지 않았다.
- 원본 코드에서 직접 생성하지 않는 EFT·외부 모드의 표시값은 이번 모드 원본만으로 배제하거나 번역 가능 여부를 확정할 수 없다.

## 7. 완료 기준 및 전달 내용

**R002 원본 후보 분류 및 정적 회귀 조사 회차 완료.** 새 번역/코드 수정 불필요로 판정하되, **인게임 번역 완료/정상 작동 검증 완료로는 판정하지 않는다**. `handoff.json`의 schema-2 후보별 근거와 위 CSV·원본 호출 경로가 R001 이후 추가된 증거이다. 원본 R001 누적본의 번역 및 기능을 바이트 단위로 보존한 소스 ZIP을 인계한다.
