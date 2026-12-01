# Sankese Arms 1.0.0 R005 — F12 설정 번역 및 누적 정적 감사

## A. 기준·docs·버전
- 기준 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R004-Source.zip` (원본 변경 없이 별도 작업 디렉터리 추출).
- 제공된 원본: `SankeseArms-main.zip`; 저장소의 CHANGELOG 2.0.0과 공식 페이지의 공개 패키지 1.0.0 표기가 다르므로 공개 패키지 버전은 **사용자 확인 1.0.0**, 소스 동등성은 **미확인**.
- F12 개별 플러그인 버전: `com.sankese.malorian3516` **1.0.0**, `com.yama.stanceweaponexclude` **1.1.0**. 이는 각각 BepInPlugin 속성으로 확인하며 공식 패키지 1.0.0과 혼동하지 않음.
- 읽은 현행 규칙: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `config-ui/README.md`.

## B-0. 등록→전달→최종 표시 흐름
| 원본 모드 경로 | 원본 공급 → F12 | 애드온 경로 | 기존 값/동작 보존·한계 |
|---|---|---|---|
| Malorian Grip 4개 | `Malorian3516.Plugin.Awake`의 `Config.Bind("Grip", ...)`가 원본 Label/Description을 등록 | `src/Plugin.cs`의 `ConfigurationManagerHooks.Enable` → `src/ConfigurationManagerHooks.cs` `AfterBuildSettingList` → `src/ConfigManagerProfiles.cs` `Resolve` → `config-ui/com.sankese.malorian3516.json` | float 범위 0~1·0~2, 원래 기본값, 계산·셰이더 원본 코드 변경 없음 |
| Malorian Animations 2개 | `AnimSet.Init` `cfg.Bind("Animations","Animation set",AnimationSet.Cyberpunk,...)` 및 `HandDiag.Init`의 `Log hand data` | 같은 F12 패치, 선택지 출력은 `ResolveValue`/필드 그리기 보강 훅 | enum 저장값 Cyberpunk/CyberpunkLeftHanded/EFT_Experimental 불변; 설정 변경 시 서버·게임 재시작 주의, 진단 로그 값 불변 |
| Stance Weapon Exclude 1개 | `StanceWeaponExclude.Plugin.Awake`의 `Config.Bind("Excluded weapons","Weapon template ids",...)` | 동일한 애드온 F12 설정 표시 경로, GUID로 프로필 분리 | 문자열 기본 템플릿 ID, Parse/패치 조건 불변; Stance Overhaul 미설치 시 기존 원본의 정상 생략 조건 유지 |

## 검증 경로 별칭
- `ConfigManagerProfiles.cs` `Resolve` — 실제 연결 `src/ConfigManagerProfiles.cs`의 `Resolve(ConfigUiSource source)`; 설정명·설명·카테고리를 출력 모드별 표시값으로 변경하는 데이터 조회 단계.

## B-1~B-4. 독립 공급원·표시 경로·의미 검수
- 원본 전체 `Config.Bind`·`cfg.Bind` 호출 재검색으로 **설정 7개**를 확인(처음 계획한 5개에서 +2개). 설정 범위: Grip 4개(Opacity, Glass mask, Tint brightness, Gloss), Animations 2개(Animation set, Log hand data), Excluded weapons 1개(Weapon template ids).
- 카테고리 3개와 AnimationSet 열거형 선택지 3개를 사용자 **표시 문자열**로 번역함. 내부 `ConfigDefinition`, enum 저장 값, 문자열 템플릿 ID는 수정하지 않음.
- F12 프로필에서 7개 정확한 원문 설정명 및 7개 설명 guard를 원본에 대조함. `Animation set` 원본 설명은 C#에서 4개 리터럴을 연결하므로 결합 결과로 비교함. 로그·아이템 내부 ID와는 구별하여 공급 원문으로 취급하지 않음.
- 원본 등록과 애드온 표시 훅·언어 분기는 정적으로 이어지지만 F12 실제 모드 DLL 로드, 빌드·런타임 렌더링은 미확인. `Animation set` enum 3종 화면 표시도 컴파일/실게임 미확인.
- 조준경/총기 128종 **384개 이름·약칭·설명 원문**, Mauser 퀘스트 4개 **20개 활성 문구**를 원본에서 독립 재추출하여 번역 프로필 8개 **404행**과 대조함; 키/원문 불일치 0, 범위 밖 중복·추가 0. 이는 인게임 성공이나 한국어 의미 전수 검수의 증거가 아님.

## C. 변경 내역/범위
- 추가 `config-ui/com.sankese.malorian3516.json`: 카테고리 2개, F12 설정 6개, 선택 표시값 3개.
- 추가 `config-ui/com.yama.stanceweaponexclude.json`: 카테고리 1개, F12 설정 1개.
- 변경 `build/build_supported_mods.py`: 두 플러그인 GUID에 대한 지원 모드 목록용 대응 2행만 추가; 다른 로더/번역 규칙 변경 없음.
- 변경 `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`, `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `note/번역지원모드목록.md`: 두 F12 프로필의 근거·목록 동기화.
- 근거 `docs/reference-data/SankeseArms-1.0.0/F12/`의 원본 C# 3파일, 조사 및 인계 `docs/records/work-history/20261130_SankeseArms_R005/`.
- 기존 Sankese 아이템·퀘스트 번역 8개 프로필과 기존 R001~R004 조사 기록 보존. C# 실행 소스, 원본 모드 및 다른 F12 설정 변화 없음.
- `note/update.md`는 공개 릴리스 기준 차이가 확정되지 않은 상태여서 변경하지 않음.

## D/E. 검증 및 판정
- 원본 F12 설정 7/7개와 3개 enum 표시 선택지, 원본명 guard 7/7개, 설명 guard 7/7개, 버전 JSON↔원본↔CSV↔대장 2/2개 정적 대조.
- `build/validate_translations.py` 전체 프로필 검사 통과, `build/verify_release.py source` 통과, `docs/tools/verify_workflow.py documents` 실행 예정/결과 별도 보고, 원본 404행 대조 통과.
- schema 2 원본 후보 **5,621개** 및 이전 회차 인계 전부 유지. 자동 추출에는 비표시 문자열과 미검토 파일도 포함되므로 후보 수=미번역 수 아님. 완료 옵션은 남은 blocked/pending 때문에 미통과가 정상임.
- .NET CLI / PowerShell / SPT 실제 런타임 미보유: 실제 C# 빌드·게임 설치·F12 표시·언어전환·설정값 저장/재시작 효과·인게임 퀘스트는 **미검증**.
- 이 ZIP은 **전체 애드온 소스 누적본**이며 동작 확인된 설치용 배포 ZIP/DLL이 아님.
