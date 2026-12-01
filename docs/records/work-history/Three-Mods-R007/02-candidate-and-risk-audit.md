# R007 후보 재추출과 파일별 조사 기록

## 원본 전수 목록의 동일성
| 모드 | 원본 파일 | 독립 재추출 후보 | 이전 기록과 SHA/ID 대조 | 이전 인계 translated / source_kept / blocked |
|---|---:|---:|---|---|
| The Judge | 28 | 963 | 완전 일치 | 57 / 0 / 906 |
| Lots of Ammo | 30 | 2,435 | 완전 일치 | 54 / 102 / 2,279 |
| WTT Legends | 38 | 2,219 | 완전 일치 | 118 / 8 / 2,093 |
| **합계** | **96** | **5,617** | **세 원본 모두 동일** | **229 / 110 / 5,278** |

- 이전 인계의 `translated` 229와 `source_kept` 110은 원본 발생 위치별 상태이지 고유 번역 행 수가 아니다. WTT의 배포 Debug 복사 위치 63개가 중복 포함된다. The Judge의 small_ui 47개는 별도의 직접 GUI 경로다.
- `judge/ammo/legends-inventory-reextracted.json`은 **현재 원본 ZIP에서 다시 생성**했으며, 기존 세 `inventory.json`의 원본 파일 해시·후보 ID 집합·source_digest가 모두 일치했다. 재추출기만으로 누락된 UI 경로를 입증할 수 없다는 한계가 있다.
- `source-file-matrix.csv`에는 각 원본 파일 96개의 SHA-256, 문자열 후보 수, 이전 인계 판정, 코드 역할, 잔여 증거 경계를 기록했다. **이 파일은 파일별 코드 역할에 대한 정적 분류이지 후보 5,617건을 전부 사람 눈으로 의미 검수했다는 증거가 아니다.** blocked 5,278건을 형식 합격을 위해 전부 non_target으로 바꾸지 않았다.
- WTT 빌드 산출물의 DLL/PDB 6개는 동작·내장 텍스트 직접 확인이 없는 **불투명 바이너리**로 표시했다. `bin/Debug`의 JSON 아이템 원본은 루트의 두 JSON과 바이트가 일치했으며, 내용상 서로 다른 아이템이 아니다.

## 실제 항목별 재검토한 대상
- **The Judge:** `Package/db/CustomItems/thejudge.json` 19종×3 필드, `Client/JudgeIronSights.cs` 표시·포즈·F12 경로, `Server/Judge.cs` 2개 `Preset.Name`, `Server/MordidaOffers.cs` 상인 판매 식별자, `Client/JudgePreviewAmmo.cs` 장전·미리보기 ID.
- **Lots of Ammo:** `Server/db/CustomItems/*.json` 36종×3 필드, `SharedItems/msga/*.json` 16종×3 필드, `SharedLocales/msga/en.json`의 단일 구경 표기, `LotsOfAmmoLoader.cs` 설치 분기. `package.json`/`src/*.ts`는 구형 TypeScript 자료로 현행 C# 진입점과 구별했으며 설치 런타임 내 구형 코드 활성 여부 자체는 미실행이다.
- **WTT Legends:** `Resources/db/CustomItems/*.json` 21종×3 필드, `weaponPresets[]._name` 2종, `EcoQuestHelper`의 12개 사살조건, 서버 진입점과 판매 설정 및 Debug 복사본. 원본 L115A3 설명 끝의 잘린 `over extremely`는 현재 원문 결함으로 유지했다.
- 일반 탄약 설명에서 원문에 **숫자로 명시된 값의 종류**가 번역에서 사라졌는지를 정적 대조했고 누락은 없었다. 숫자를 한글로 풀어쓴 경우나 같은 구경이 원문에 반복된 경우는 별도로 취급한다. 이 수치 검사만으로 의미·문법·아이템 성능 정확성이 검증되는 것은 아니다.

## 남아 있는 실증 과제
1. SPT 4.1.6 + WTT CommonLib 실제 서버에서 원본 locale 덤프를 확인하여 `source`·부모 병합 결과가 맞는지 대조한다.
2. The Judge의 F9/F12 창 한글 글꼴과 자세 값 저장·초기화, 창 닫기 및 언어 전환을 확인한다. 전용 Harmony 훅의 런타임 설치는 현재 미실행.
3. The Judge의 두 프리셋 이름이 게임에서 어떤 위치에 실제로 표시되는지 확인한다. 화면의 최종 소비자를 입증하기 전에는 가상의 locale 키를 만들지 않는다.
4. Lots of Ammo 단독 / MSGA 동시 설치 시 공유 탄약 16종의 Name·Description과 출처명, `.410` 로케일을 실측한다.
5. WTT Legends 무기 21종의 표시와 기존 퀘스트 12개 사살 조건 정상 동작을 확인한다.
6. WTT의 DLL·PDB를 포함한 바이너리와 게임 실행 환경은 이번 환경에서 분석·실행하지 않았으므로 완료 판정을 내리지 않는다.
