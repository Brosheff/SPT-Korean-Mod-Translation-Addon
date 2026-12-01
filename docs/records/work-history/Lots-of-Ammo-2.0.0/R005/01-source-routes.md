# R005 — 적용 경로와 보호 범위

## A. 대상과 버전
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Lots-of-Ammo-2.0.0-R004-Source.zip`; 현행 문서 `docs/AGENTS.md` 및 번역·인계 전문 지침 확인.
- 원본 `Lots-of-Ammo-2.0.0.zip`, SHA-256 `613777f8a437f430f2269d92fc2d369310b91a3a91cfd68162ded303a68afa3c`.
- 대상: 선택적으로 등록되는 12/70 6종, .410 6종, .700 Nitro 4종의 48개 원문 필드. R003·R004 기존 108행과 MSGA 원문·번역 48행 불변.

## B-0 / B-1 / B-2 — 등록부터 표시까지
- 원본 공급자: `LotsOfAmmoLoader.OnLoadAsync()`는 `MsgaGuid`를 사용하여 공유탄 등록을 조건부 실행합니다. 선택적 등록은 WTT CommonLib 3.0.6의 `CustomItemServiceExtended.CreateCustomItems`와 `CustomLocaleService.CreateCustomLocales`를 사용합니다.
- 애드온 등록: `src/AddonBridge.cs:AfterMerge`는 원본 로케일과 SPT 번역 병합 결과를 받아 `ClientLocaleModOverlay.Apply`를 호출합니다. `src/EditableProfiles.cs`는 모드 설치 여부에 관계없이 모든 JSON 프로필을 로드합니다.
- 이번에는 기존 MSGA `locale` 48개가 영어 원문·키 모두 같음을 확인했습니다. `src/ClientLocaleModOverlay.cs`는 같은 key/source를 매칭하는 첫 후보만 사용하며, `mod_id`를 현장 설치 모드 확인에 쓰지 않습니다. 따라서 `translations/Lots of Ammo.json`에 복제하면 로드 순서가 바뀌어 출처 표기·결과가 달라질 수 있습니다. 중복 추가를 하지 않습니다.
- 출력: 글로벌 아이템 Name·ShortName·Description. 새로운 F12·UI·퀘스트 없음. 실제 서버 raw `kr`/`kr-en` 및 다른 모드 덮어쓰기 가능성은 미확인.

## B-3 / B-4 — 독립 대조와 예상 출력
- 원본 JSON 공급원을 먼저 열어 16개 ID·48개 source를 재추출했고, 인게임 소비는 EFT 아이템 글로벌 로케일 세 키로 별도로 추적했습니다. 기존 MSGA 프로필의 48개 키·원문·번역 및 `LocaleDisplayRules` 소비 규칙을 대조했습니다.
- `kr`/`kr-en`: 이름은 영문 유지, 설명은 한국어 번역에 `[영어 Name]` 머리말과 프로필 출처명 자동 추가. `en`: 원문. 실제 인게임·WTT 호출 결과는 미실시.
- 원본 GUID 감지·저장·아이템 성능·배포 에셋은 변경하지 않습니다. 기존 번역 JSON·실행 코드·상인·퀘스트·아이템 ID는 변경하지 않습니다.
- 후속 조사: MSGA 1.20.0 실제 서버 원본 및 게임에서의 `Caliber410g` 값, 로케일 출처명 표시 확인. 현재 가드가 빈 `raw`에는 무조건 적용되지 않는다는 점을 포함해 최종 적용 확정을 보류합니다.
