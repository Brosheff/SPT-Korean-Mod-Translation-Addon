# Nicotine 0.1.2 — R004 원본 역대조·회귀·인계 결과

## A. 기준과 조사 범위

- 입력 누적 소스: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Nicotine-0.1.2-R003-Source.zip` (SHA-256: `a4ab951c31e110f905d5ce6638922ece5d4ae059bf4ce1d4ee77e76c8b29c415`).
- 대상 원본: `docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip` (SHA-256: `8918b4237b256f4d98dab9c0eccc98c26d0d4e61d7f3e0f4bbe507ff31bacfd4`). 사용자 제공 원본 ZIP과 보관 원본의 SHA-256이 일치함.
- 출발: R003의 기존 알림 17행, F12 4개·분류, 동적 서버 설명 후처리. 원본은 수정하지 않음. R004에서 클라이언트·서버 실행 코드는 변경하지 않음.
- 직접 확인: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md` 공통 코드 및 원본 경로 절, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `배포_업데이트노트_작성지침.md`, `tools/VERIFY_WORKFLOW.md`와 R001~R003 인계 내용.
- 원본 파일 23개(클라이언트·서버 C# 17개, 프로젝트/솔루션/README 기타 6개), 인벤토리 추출 후보 339개를 R003 인계와 ID/해시로 대조. 각 행은 `candidate-audit.csv`에 개별 기록, 범주 집계는 `candidate-categories.json`, 파일별 역할과 B-0/B-3/B-4 설명은 `original-file-review.md`.

## B. R004 발견 사항 및 판정

1. **`No lighter`는 번역되지 않은 알림이 아니라 별도 실패 콜백 문자열이다.** `LighterRule.Prefix`의 일반 알림 `You need a lighter or matches to smoke.`는 R001 프로필 1행과 연결되어 있다. `callback?.Invoke(new Result<IMedsController>(null, "No lighter"))`는 UI 표시 지점이 원본 소스에 없어 런타임 전달/화면 표시를 입증할 수 없다. 내부 콜백 값을 변경하거나 임의 전역 오류 훅을 만들지 않는다. 이 경계는 미확인.
2. **`USE TIME`/`sec`는 Nicotine 자체 영어 UI가 아니라 바닐라 `.Localized()` 키다.** `PackEffects.PerCigarette`에서 `FoodDrink` 속성을 변환하면서 해당 조회값을 UI 문자열에 붙인다. 기본 한국어 로케일의 실제 출력은 미관찰이지만 임의 추가 번역/저장 키 변경은 하지 않음.
3. **서버 설명은 정적 번역기 존재와 실제 적용 성공을 구분한다.** `NicotineDatabase.RegisterDescriptions`는 설정마다 다른 영어를 모든 언어에 등록한다. R003의 `NicotineLocales`에 맞는 후처리 순서/원문 문법 가드가 소스로 작성되어 있으나 실제 SPT 4.1.6 서버 `LocaleTable` 변환기 실행/최종 게임 아이템 설명/언어 전환은 입증되지 않음. `[원문 이름]` 머리말이 실제 기존 로케일에 존재하는지도 서버 스냅샷이 없어 판단하지 못함.
4. **R001 알림 기본값은 서버 설정 수정으로 달라질 수 있다.** 이 경우 R001 exact 번역 규칙은 의도적으로 적용되지 않고 사용자 정의 문구는 원문으로 남는다. 기본 문구의 R001 연결과 사용자 지정 영어의 포괄적 번역을 혼동하지 않음.
5. 후보 339개는 표시 문구 339종이 아님. R003 manifest에서 `translated` 처리한 28개는 정적 연결 근거가 존재하며, 추가 32개는 R003 서버 동적 설명 원문 구성 조각, 3개는 `PackEffects`의 기본 로케일 키, 1개는 표시 여부 미확인 콜백. 나머지 **275개**는 로그·식별자·애니메이션명·메타데이터·F12 연결된 조각·문구 구성용 내부 토큰 등으로 각 원본 파일의 사용처에 따라 분류됨. 275개를 모두 별도 번역해야 한다고 판단하지 않음.
6. `NicotinePlugin.cs`와 `NicotineMetadata.cs`의 실제 버전 `0.1.2` 및 사용자 제공 ZIP 해시를 재확인. `translations/Nicotine.json`과 `config-ui/com.nicotine.client.json`의 `mod_version=0.1.2`, 버전 대장과 근거 CSV가 일치. 프로필 버전 변경 없음.

## C. B-4 기능·언어 경계의 예상/관찰 분리

| 기능 | 독립 소스와 애드온 연결의 정적 예상 | 실제 빌드·SPT 관찰 |
|---|---|---|
| 알림 | GUID → `notifications` 17행, 숫자는 regex 캡처. 원본 알림 시간/아이콘 그대로 | 런타임 미실시 |
| 라이터 사용 불가 | 화면 알림 1행 번역, `No lighter` 콜백 값 불변 | 콜백의 후속 표시 미확인 |
| F12 | 4개 설정의 표시명·설명과 General 분류, 원래 bool/키 보존 | F12 실화면 미확인 |
| 아이템 설명 | 검증된 suffix를 `kr`/`kr-en`에서만 후처리, 기존 설명을 보존하도록 코드 작성. 영어 무개입 | locale 병합 순서·한국어 머리말·수치 및 설치 모드 동작 미확인 |
| 속성 표기 | `"USE TIME".Localized()`/`"sec".Localized()`는 게임 기본 로케일 그대로 | 한국어 최종 문자열 미확인 |
| 기타 게임 기능 | 원본 게임플레이·중독 상태·라우터·버프 로직 무변경 | 사용/애니메이션/Fika 실제 회귀 미실시 |

## D. 변경·회귀 및 공개 문서

- R003와 비교하면 런타임 C#(`src`, `server-src`), JSON(`translations`, `config-ui`) 및 빌드 필수 소스는 **동일**. 신규로 `docs/tools/test_20261126_nicotine_r004.py`와 R004 감사·검증·인계 파일만 기록.
- 실제 재실행: `test_20261126_nicotine_r001.py`, `r002.py`, `r003.py`, `r004.py` 모두 종료코드 0. `build/validate_translations.py`, `build/verify_release.py source`, `docs/tools/verify_workflow.py documents` 및 `handoff`(진행 인계) 모두 종료코드 0. 명령과 실제 표준출력·종료코드는 `static-checks.txt`에 보관. 정적 통과를 빌드/인게임 통과로 표기하지 않는다.
- 의도적으로 `handoff --require-complete` 최종 완료 검사를 추가 실행한 결과 **종료코드 1(미통과)**. 기존 인계상 보류 후보와 실행 증거 부재가 있으므로, 일반 schema 2 인계 검사 통과를 최종 완료로 판정하지 않는다. 실패 출력 역시 `static-checks.txt`에 기록.
- `note/update.md`는 최신 공개 버전 대조와 승인된 배포 범위가 확보되지 않아 변경하지 않음. `note/번역지원모드목록.md`의 기존 알림·F12 범위도 현재 인게임 서버 설명 미검증 상태이므로 임의 확대하지 않음.
- `--require-complete` 인계 검사는 **전체 완료 선언 불가**: 원본 콜백 화면 출력·서버 동적 설명 최종값·C# 빌드/인게임 상태 미확인. 일반 schema 2 진행 인계 검사는 구조 정합성을 판단하는 용도로만 수행.

## E. 남은 정확한 검증 경계

1. EFT `Callback<IMedsController>` 오류를 누가 화면으로 출력하는지 실제 바이너리/게임 UI에서 확인해야 함. `No lighter`가 보이는지 확인하기 전 임의 번역 금지.
2. SPT 4.1.6 서버에서 설치된 Nicotine 0.1.2의 4개 아이템 `{id} Description` 최종 `kr`·`kr-en` 값을 확보하고, R003 parser가 문구/버프/설정별로 실제 맞는지 확인해야 함. 특히 기존 설명 머리말 `[원문 이름]`과 모드 출처 구조를 대조해야 함.
3. 컴파일러 및 게임 실행 환경이 없어 C# DLL 빌드, 실제 설치 ZIP, 레이드·F12·상태 저장·아이템 속성 UI·Fika 실행 검증을 하지 않음.
4. 사용자가 직접 바꾼 금단 알림·버프 스킬명·비정상 `config.json`·동적 추가 문단 등은 일치하지 않을 때 원문 보존하도록 작성된 제한된 적용 범위이며, 전체 사용자 지정 구성 번역을 완료했다고 주장하지 않음.

**결론:** R004 원본/후크 정적 역대조와 문서화는 수행했으나 Nicotine 전체 인게임 적용 완료 조건은 충족하지 못함. 다음 검증은 정확히 위 1~3의 실제 소비/최종 표시 경계가 우선.
