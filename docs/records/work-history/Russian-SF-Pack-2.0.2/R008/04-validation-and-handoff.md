# Russian SF Pack 2.0.2 — R008 설치본 기준 검수·인계

## 1. 발견 오류·원인
- 사용자 SPT 4.1.6 설치본 `Russian-SF-Pack_4.1.zip`과 과거 제공 `Russian-SF-Pack-2.0.2.zip`은 아이템 정의와 빌드 구성이 다릅니다.
- 사용자가 실제 게임에서 확인한 `Kalashnikov AKM Zenitco Gen.4 Bullpup` 이름·설명 영문 노출은 설치본의 `db/CustomItems/Zenitco_bullpup_AKM.json`에서 추가된 ID에 대한 번역 프로필 키 부재와 일치합니다.
- 함께 같은 설치본에만 있는 AKM 계열 3개 부품과, 이전 ORSIS·SVCh 중복 ID 문제를 분리한 ORSIS 24인치 총열의 새 ID도 기존 프로필에는 번역 행이 없었습니다.
- **설치본에서 새 아이템 ID 5종/15필드 누락 확정**. 최신 DLL 등록 순서/게임 내 표시 경로는 C# 최신 소스와 게임 환경이 없으므로 실행 확인하지 못했습니다.

## 2. 원본 조사 범위
- 설치본 `db/CustomItems/**/*.json`: 18 파일, 127 고유 아이템, `locales.en.{name,shortName,description}` 381필드 원문 전수 대조. R008 CSV에 필드별 원본 파일·키·원문·번역을 보존했습니다.
- `db/CustomAssortSchemes/prapor_assort.json`: 127개 구성 항목, 17개 완성 무기 판매 제안, 거래 가격/상인 레벨 참조·부모 체인 정적 확인. 신형 AKM 판매 ID 존재.
- `bundles.json` 경로·최신 `Russian-SF-Pack.dll` 존재 확인. 최신 DLL 내부 코드는 소스 부재로 미검증.
- 기존 개발자 ZIP의 `RussianSFPack.OnLoad` 로더·퀘스트 코드, 애드온 `src/AddonBridge.cs`, `src/ClientLocaleModOverlay.cs`, `src/LocaleDisplayRules.cs`의 로케일 합병·표시 규칙을 대조했습니다. 이전 코드가 최신 설치 DLL의 모든 동작을 증명하지는 않습니다.
- 사용자 실제 스크린샷 및 `kr.json`/`kr-en.json` 진단에서 새 AKM 영문 UI·미등록 번역 후보 확인. 서버 후처리 모든 경우를 단정하지 않았습니다.

## 3. 실제 변경 파일·내용
- `translations/Russian Special Forces Pack.json`: 이름·약칭·설명 5종×3=15행 추가. 이전 366행 완전 동일, 총 381행. 다른 모드의 `translations`, 원본 mod, 서버 DLL, C# 로더 수정 없음.
- `docs/reference-data/Russian-SF-Pack-2.0.2/R008/`: 설치본 `db/` 및 `bundles.json` 원본 비교 자료. 기존 R007 번역 프로필 해시를 고정 사본 `docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json`으로 보관.
- `docs/tools/test_russian_sf_pack_r001.py`~`r007.py`: 과거 366행 원문·번역 정적 감사의 입력만 R007 고정 사본으로 지정. 역사적 검사 내용은 변경하지 않았습니다.
- `docs/tools/test_russian_sf_pack_r008.py`·`test_russian_sf_pack_r008_negative.py`: 신규 설치본 381필드 원문·ID·판매 구성 및 오염 데이터 거부 검사.
- `docs/records/work-history/Russian-SF-Pack-2.0.2/R008/`: 변경 비교표, 원본 후보 목록/인계, 번역 문맥·원문/의미 검수, 381행 상세 감사표, 실제 검사 로그와 이 인계 기록.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv` 및 `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: 실제 사용자 설치본 출처와 버전·해시/검수 범위 갱신. 모드 버전은 2.0.2 유지.

## 4. 검사·회귀 판정
- R001~R007 기존 7개 정적 회귀 검사 **통과**(고정 R007 입력 기준).
- R007 이전 오류 주입 검사 4건, R008 오류 주입 검사 7건 **의도한 오류 거부**. R008 검사는 누락 행, 기존 366행 변경, 원문 불일치, 중복 번역 키, 의도한 한국어 번역 오염, SVCh/ORSIS 중복 정의 재발, AKM 상인 참조 불일치를 거부.
- R008 설치본 기반 정적 검사 **통과**: 18개 JSON/127 고유 아이템/381필드 프로필 연결/17개 프라퍼 제안/기존 366행 불변.
- `python -B build/validate_translations.py` **통과**(전체 160 프로필). `build/verify_release.py source`, `build/check_csharp_delimiters.py`, `docs/tools/verify_workflow.py documents` **통과**.
- schema 2 `verify_workflow.py handoff` 비완료 모드 **통과**: R007의 21,149개 과거 후보를 별도 보존하고 실제 설치본 후보와 강제 대조. `--require-complete`는 **실패(예상된 미완료)**: 7,355개 광범위 원본 후보의 전수 classification/review 및 현재 DLL/게임 증거가 채워지지 않음. JSON 추출기의 파일명·경로·기술 속성 문자열 후보를 모두 인게임 미번역으로 계산하면 안 됨.
- `/mnt/data`의 별도 출력 원본 ZIP `Russian-SF-Pack_4.1.zip` SHA256: `a4a1af1840aa2c10483a7bc1b9d8a33ff7e3e0eea82460a06f78306a0b29d8e4`.

## 5. 실제 환경 미확인 및 다음 검증
- 현재 환경에는 `dotnet`/`mono`/`pwsh` 및 실제 SPT 4.1.6 서버·게임이 없어 DLL 컴파일, WTT 실제 아이템 등록, C# 실행 계약, 설치 ZIP 게임 실행, 한국어/한영병기/영어 전환 확인을 수행하지 못했습니다.
- 실제 서버의 최종 로케일 덮어쓰기, 다른 모드 동일 ID 사용, DLC/후처리 출처는 완전히 배제하지 못했습니다.
- 실제 게임에서 첫 번째 신고된 AKM 및 함께 확인한 부품·ORSIS의 Name/ShortName/Description이 적용되는지 확인이 필요합니다. 이상이 남으면 최신 게임 로케일 보고서와 서버 로그로 로더 이후 덮어쓰기 경로를 추적해야 합니다.
- R007의 오래된 개발자 소스 기반 SVCh/ORSIS 중복 기록은 **당시 원본에 대한 역사적 판정**으로 보존합니다. 최신 사용자 설치본 127종에서는 해당 중복이 재현되지 않았습니다.

**판정:** 요청된 5종/15필드의 번역 데이터 수정 및 설치본의 381필드 정적 역대조는 완료. 전체 schema2 전수 인계/실제 게임 검증 완료는 **아님**.
