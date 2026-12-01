# Hawks RoN Shields 0.5.0 — R004 원본 전체 역대조와 보류 경계

## A. 이번 기준과 실제 확인한 자료
- 최신 작업 기준: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-RoN-Shields-0.5.0-R003-Source.zip` (SHA-256 `f9c2e6dc044f32b4897ab18cfefb539599da294fb967dd594e05c3088e1847ea`). R003의 실행 코드/프로필을 수정하지 않고 파일별 후보 감사와 재검사를 수행한다.
- 원본: 사용자 제공 `Hawks-RoN-Shields-0.5.0.zip` (SHA-256 `74961c9d55a37b1d308ce0ef98f1e15bacb733e972b00452f3cae6e292869428`). 원본 `Server/ModMetadata.cs` = `com.hawks.ronshields`, `0.5.0`, `~4.1.6`; `Client/Shields.cs`의 `[BepInPlugin(...,"0.5.0")]` 및 `.csproj` 참조.
- 이번 답변에서 원본 및 현행 지침을 다시 열었다. `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `배포_업데이트노트_작성지침.md`, `DISTRIBUTION_LAYOUT.txt`, `tools/VERIFY_WORKFLOW.md`. 과거 기록은 인계 대상과 근거 확인에만 사용한다.
- 원본 파일 94개와 `inventory.json`의 보수적 추출 문자열 362건(서로 다른 영어 문구 수가 아닌 코드·JSON의 발생 위치별 ID)을 동일 원본 ZIP에 대조했다. 상세는 `R004-file-audit.csv`, `R004-candidate-audit.csv`에 각 원본 파일·위치·원문·사유로 수록했다.

## B-3. 출력에서 공급원으로 수행한 별도 역대조
1. **서버의 장비 등록/아이템 상세:** `Server/Shields.cs`의 `Shields.OnLoadAsync → RegisterArmorPart` 2종, `Register` 2종에서 `CustomItemService.CreateItemFromClone`의 en/ch/jp `LocaleDetails`를 확인했다. 한 번의 이름/약칭/설명 생성으로 4개 ID의 12개 키가 생긴다. R001의 `server-src/SPT_Mod_Korean_Server/HawksRonShieldsLocales.cs`는 모드 버전과 템플릿 ID, `kr/kr-en` 로케일, 기존 값·원문을 검사하며 `translations/Ready or Not Shields.json`의 12행을 읽는다. **정적 코드 연결**만 확인했고 최종 서버 스냅샷은 없다.
2. **클라이언트 방패 상세창:** `Client/ShieldItemPreview.cs`의 `ShieldItemPreview.Install → MakeArmorRows/PageAttributes → ItemAttribute.DisplayNameFunc/StringValue` 4개 문구 및 `HideGunCondition → SetItemTypeText` 1개 문구를 확인했다. `Local(en,zh,ja)`에 R002의 `HawksRonShieldsUiHooks.AfterLocal`가 후처리하도록 작성돼 있다. 현행 원본에서 5개 정확 원문과 프로필 5행을 재대조했다. 게임에서의 Harmony 설치·JIT 인라이닝·열린 창 재표시는 미검증이다.
3. **클라이언트 직접 경고:** `Client/Shields.cs`의 `Shields.Awake`가 `ItemUiContext.UnloadAmmo`에 `BlockShieldMagazineUnloadMenu`를 등록한다. 이 함수만 `NotificationManager.DisplayWarningNotification(ShieldAmmoUnloadMessage)`를 호출하고, R003의 `DisplayHooks.ProfileByPluginGuid` 및 `notifications` 1행에 연결된다. `InventoryController.UnloadMagazine`의 `BlockShieldMagazineUnload`는 같은 상수로 `FailedResult`를 반환할 뿐 직접 알림 API를 호출하지 않는다. 두 소비자를 병합하여 완료 처리하지 않는다.
4. **실패 콜백:** `Client/Shields.cs`의 `ScheduleShieldReload`, `Reload`, `Move`, `LeaveEmptyShield`, `EmptyHands`, `SelectAiWeapon`, `Select`, `DrawWithoutSidearm`, `ShieldCarry.CancelQueuedMagazine`에 서로 다른 원문 7종(총 11개 추출 발생 위치)이 사용된다. `Callback.Fail`/`Result<T>`/AI 제어 결과까지는 추적했지만 제공된 자료에 EFT 게임 측 후속 UI 소비 코드가 없다. R004에서 이 11건을 보류로 유지하고 원본 콜백 오류값이나 게임 조작은 변경하지 않는다.
5. **별개로 저장되는 프리셋 이름:** `Server/Shields.cs`의 `Register(id,en,...) → RegisterPreset(id,en) → globals.ItemPresets[key].Name = name`이 방패 2종에 호출된다. 해당 영어 문구의 추출 후보는 이미 R001 아이템명 번역 후보와 같은 위치(ID)를 공유하지만, **프리셋 저장/표시 경로는 별개의 출력 후보**이다. 제공된 모드에서는 `ItemPresets.Name`을 읽어 UI에 표시하는 EFT 측 메서드가 보이지 않는다. 아이템 로케일 번역이 프리셋 `Name`까지 자동 변경된다고 주장하지 않으며, 전역 프리셋 이름을 임의 변경하지 않는다.
6. **사용자 화면과 다른 문자열:** `FireteamPortraits.Install`의 `LogWarning` 2건, 초기화/검사 `Invalid*Exception` 문자열, 애니메이션·사운드 이벤트, 모델 및 Collider 이름, 저장·서버 ID, 원본 다른 언어 문자열, Unity/Assets/Editor의 검사 메시지를 원본 소비자 기준으로 분리했다. 에디터 도구는 SPT 실행 경로에 포함되지 않는다. 오류가 외부 로깅 화면에 표시되는지는 인게임 실행 없이 입증되지 않으며, 이를 일반 게임 UI 알림으로 취급하지 않았다.

## B. 362개 원본 추출 후보별 판단
- `translated_static`: **11건**. 기존 R001 로케일 공급 원문 5개, R002 `Local()` 한국어 소스 5개, R003 경고 상수 원문 1개. 서로 다른 번역 행/화면 수와 같지 않다. 이 건들은 이전 R003 인계의 원본 ID와 번역 경로·근거를 그대로 유지한다.
- `non_target_static`: **340건**. 실제 원본의 UI 비대상 사용처(식별/리플렉션/자산/오디오/외국어 코드/빌드 도구), 로그·예외 진단 문자열, 번역하면 안 되는 수치값을 파일과 원문 위치로 구분한다. 각 ID별 이유·범주는 `R004-candidate-audit.csv`에 있다. 본문 사용처 검토는 정적이며 사용자 화면에 노출되는 *모든* 외부 UI까지 증명하지 않는다.
- `route_pending`: **11건**. 앞서 기술한 7종 오류 콜백의 서로 다른 추출 위치. 소스상 결과/콜백 전달은 확인됐지만 최종 EFT 화면 소비자는 확보되지 않았다.
- 같은 원본 텍스트로 두 출력 경로를 갖는 **서버 프리셋 이름 2개**는 추출 ID 집합을 임의 증식하지 않고 별도 출력 경로로 보류한다.
- 파일별: 94개 원본 파일 목록·해시를 조사했다. 정적 텍스트/설정/에셋 69개, 코드 22개, 바이너리 3개(`Client/ShieldMotion.bin`, `Unity/Assets/Shields/HRT.bytes`, `Patrol.bytes`)로 구분한다. 바이너리 내부의 런타임 텍스트 렌더링은 판독·실행하지 못했다. Unity 프리팹 YAML에서는 TMP/Text 직접 표시 속성을 찾지 못했지만 이를 전체 그래픽 자산 검증이라고 부르지 않는다.

## B-4. 번역 정책·보존 결과와 확인하지 못한 경계
- `translations/Ready or Not Shields.json`의 `locale` 12행에는 원문 아이템명과 한글명/약칭/설명만 작성돼 있다. 서버 어댑터는 `kr` 및 `kr-en` 아이템 설명에 `[원문 이름]` 머리말과 `(Ready or Not Shields)` 출처, 이름의 한영병기 규칙을 생성하도록 작성돼 있다. **코드상 기대값**이며 최종 서버 사전 캡처는 없다.
- `small_ui` 5행과 `notifications` 1행은 `exact` 원문 비교·한국어 분기로 처리하도록 작성돼 있다. 다국어 원본 분기, 내구도·방어력 수치, 아이템 슬롯, AI 명령, 실패 콜백·EFT 내부 결과는 그대로 둔다. 비영어 모드와 영어 왕복의 실제 화면은 미확인이다.
- 무관한 다른 프로필과 원문 번역을 추가하지 않았다. R001~R003의 등록·로더·프로필 파일도 수정하지 않았다.

## D. R004 결과·완료 경계
- R003 대비 실행 코드/번역 데이터 파일 변경: **0개**. 이번 회차는 `docs/records/work-history/Hawks-RoN-Shields-0.5.0/R004/` 아래 감사·증거를 추가하며, 증거 범위에 맞춘 검사기만 `docs/tools/`에 추가한다.
- 기존 번역 적용 대상은 원본의 공급원/프로필/애드온 호출 관계를 **정적으로** 재검토했다. C# 컴파일, 서버 실행, SPT 게임 화면 및 조작은 미실시다. 소스 ZIP은 설치용 빌드가 아니다.
- `--require-complete` 성공을 목표로 미확인 EFT 콜백 소비자를 만들어 내거나, 검토 불가 바이너리를 검수 완료로 전환하지 않는다. 11개 콜백 후보, 프리셋 2개 출력 경로, 바이너리 3파일, 로케일 최종값·Harmony/알림 실행은 미확인으로 남긴다.
- docs 현행 지침 변경 없음(규칙 추가·변경 불필요). `docs/records/` 감사/회차 인계 갱신. 번역·지원 범위와 버전 0.5.0은 R003과 동일하므로 버전 대장·근거 CSV, `note/번역지원모드목록.md`, `note/README.md` 변경 불필요. `note/update.md`는 동일 버전 개발 회차이므로 수정하지 않는다.

## R004 최종 검사 결과
- 이번 회차에서 직접 실행한 명령과 종료코드는 같은 폴더의 `static-checks.txt`에 기록했다.
- `python -B docs/tools/test_20261126_hawks_r001.py`부터 `r004.py`까지 총 4개 모두 종료코드 0.
- `python -B docs/tools/test_20261126_nicotine_r001.py`부터 `r004.py`까지 총 4개 모두 종료코드 0.
- `python -B build/validate_translations.py`는 `OK: 152 profiles`와 종료코드 0, `python -B build/verify_release.py source`는 `OK: runtime source/F12 checks`와 종료코드 0.
- `python -B docs/tools/verify_workflow.py documents`와 R004 `handoff`는 종료코드 0. 반면 `handoff --require-complete`는 **미검증 대상과 단계가 남아 종료코드 1(23개 미완료 항목)**이었다. 완료를 가장하지 않았다.
- 원본 94개 파일/362개 후보 ID의 무결성, R003 코드·프로필 보존, 신규 ZIP 무결성은 별도 파일 비교 및 패키지 검증으로 확인한다.
- 실제 C# 컴파일, SPT 서버·클라이언트 실행과 화면·전투·설정 기능 검증은 수행하지 않았다. 이 단계의 결과는 소스 기반 정적 조사·회귀 검사이지 게임 작동 증명이 아니다.
