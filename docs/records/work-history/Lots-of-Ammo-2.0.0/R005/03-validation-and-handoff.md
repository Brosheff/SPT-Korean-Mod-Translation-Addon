# Lots of Ammo 2.0.0 — R005 검증 결과와 인계

## 확인된 범위
- 기준 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Lots-of-Ammo-2.0.0-R004-Source.zip`, 대상 원본: `Lots-of-Ammo-2.0.0.zip` (SHA-256 `613777f8a437f430f2269d92fc2d369310b91a3a91cfd68162ded303a68afa3c`).
- `Server/db/SharedItems/msga`의 12/70 6종, .410 6종, .700 Nitro 4종: ID 16개, 영어 로케일 48개를 기존 `translations/Make Shotguns Great Again!.json`의 48개 행과 개별 대조함. Source/ID 48/48 일치. 기존 한국어 설명 16개를 그대로 사용하고 탄약 이름/단축명 32개는 원문 유지.
- 기존 `translations/Lots of Ammo.json`의 108개 행 및 MSGA 기존 행은 수정하지 않음. 중복 번역 추가 없음. 기존 `ClientLocaleModOverlay`는 설치 플러그인을 필터하지 않고 실제 키/영어 원문으로 로케일을 적용하도록 되어 있어, MSGA가 없어도 LOA 공유탄에 기존 번역을 적용할 수 있다는 **정적 가능성**을 확인함.
- `Server/db/SharedLocales/msga/en.json`의 `Caliber410g = .410`과 MSGA 기존 프로필의 `.410/76`은 다르나, 원본을 임의로 변경하거나 추측성 키·변형을 추가하지 않았음. `Caliber410g`의 실제 런타임 결과는 미확인.

## 실제 변경
- 신규: `docs/tools/test_lots_of_ammo_r005.py` (48개 원본 필드·중복·분기·간단한 실패 주입 정적 검사).
- 신규: `docs/records/work-history/Lots-of-Ammo-2.0.0/R005/` 내 원본 적용 경로, 48개 후보별 감사, 기준선, 인벤토리, schema 2 인계 및 이번 기록.
- 수정: `docs/records/versioning/`의 Lots of Ammo 2.0.0 행 (버전 변경 없이 R005 정적 확인 범위만 보완).
- **변경하지 않은 것:** 애드온 `src/`, `server-src/`, `translations/`, `config-ui/`, 원본 Lots of Ammo ZIP, MSGA 기존 프로필, `note/update.md`.

## 실행한 검사
- `python -B docs/tools/test_lots_of_ammo_r003.py`: 통과. R003 기존 60필드 보존.
- `python -B docs/tools/test_lots_of_ammo_r004.py`: 통과. R004 기존 48필드 보존.
- `python -B docs/tools/test_lots_of_ammo_r005.py`: 통과. 공유탄 16종 48필드, 기존 MSGA 프로필 재사용, 중복 0건 및 실패 주입 검출.
- `python -B build/validate_translations.py`: 통과. 기존 159개 번역 프로필 검사.
- `python -B build/audit_locale_integrity.py`: 통과. 동일 source 충돌 및 로케일 용량 검사.
- `python -B build/verify_release.py source`: 통과. 소스/F12 정적 검사.
- `python -B build/check_csharp_delimiters.py`: 통과. C# 구분자 사전 검사.
- `python -B docs/tools/verify_workflow.py documents`: 통과.
- `python -B docs/tools/verify_workflow.py handoff --original /mnt/data/Lots-of-Ammo-2.0.0.zip --inventory docs/records/work-history/Lots-of-Ammo-2.0.0/R005/inventory.json --manifest docs/records/work-history/Lots-of-Ammo-2.0.0/R005/handoff.json`: 일반 인계 검사 통과.
- 위 인계 검사 `--require-complete`: **미통과**. R003·R004에서 인계된 다른 문자열 후보와 파일 검토/실제 서버·게임 확인이 완료되지 않았으므로 보류한 상태임(2,303건의 구조적 미완료 보고. 모두 번역 누락이라는 뜻 아님).

## 남은 미확인/위험
- MSGA 실제 1.20.0 서버 원본 미제공; LOA 원문과 **현재 애드온 MSGA 프로필**의 일치만 확인함. 두 모드 동시 설치/LOA 단독 설치에 따른 서버 최종 raw `kr`/`kr-en`·다른 모드 번역과의 우선권·게임 표시를 실행하지 않음.
- 기존 MSGA 프로필의 설명 자동 출처가 `(Make Shotguns Great Again!)`이므로 MSGA 미설치 상황에서도 LOA가 등록한 탄약 설명에 이 출처명이 표시될 수 있음. 현재 `Apply`에 모드별 실제 등록 출처 정보가 없어 수정을 보류함. 단순 프로필 복제로 해결하면 반대의 설치 상황에서 출처가 바뀔 수 있음.
- `Caliber410g` 값 차이는 이번 48개 번역 대상이 아니고 현재 한국어로 번역할 내용이 아니므로 원본 유지. 런타임 확인 필요.
- .NET 컴파일 및 SPT/WTT 인게임 검증, 설치 배포 패키지 생성은 미실시. 소스 누적 ZIP만 제작함.

## 후속 회차
- WTT 서버 로케일에서 두 설치 조합의 16개 ID·48키, `Caliber410g` 최종값을 확인하고, 실제 번역/설명 출처 표기를 조사해야 최종 적용을 판정할 수 있음.
- 아직 원본 전체 자동 추출 후보와 미해석 원본 파일을 모두 판정하지 않았으며, `--require-complete`에 맞춰 후보를 삭제하거나 임의 완료 처리하지 않음.
- 다음 대상 모드는 원래 계획상 WTT Legends 1.0.1이며, 착수 시 원본 소스·docs 지침을 다시 확인해 별도 회차로 진행해야 함.
