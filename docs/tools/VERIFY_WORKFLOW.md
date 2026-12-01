# GPT 선택 검사 도구 안내

`docs/tools/`은 GPT가 작업을 조사·기록·감사할 때 사용하는 도구만 보관합니다.
**이 폴더와 `docs/` 전체는 빌드에 필수가 아니며, 빌드 스크립트는 여기 파일을 읽지 않습니다.**

## 일반 빌드와 배포

프로젝트 루트의 `BUILD_DISTRIBUTION.cmd`가 `BUILD_DISTRIBUTION.ps1`을 호출합니다.
독립된 `build/` 폴더에는 필수 정적 검사·번역 검증·지원 목록 생성·배포 무결성 검사가 있습니다.

```text
python build/verify_release.py source
python build/validate_translations.py
python build/verify_quartermaster_contracts.py
powershell -NoProfile -File build/run_runtime_contracts.ps1
python build/build_supported_mods.py
python build/verify_release.py distribution --stage <스테이징 폴더> --zip <배포 ZIP>
```

빌드 도중 NuGet은 온라인 패키지 소스를 사용하지 않도록 운영체제 임시 위치에 설정을 생성하고 종료 시 정리합니다. `docs`에 NuGet 설정이 없어도 됩니다.
빌드 도구는 현행 소스·JSON·참조 DLL·배포 대상만 검사하고, 과거 `Upload/`·작업 기록·기타 백업을 검사하지 않습니다.

빌드 사전 검사(`build/verify_release.py source`)는 C# 전체 소스에서 프로젝트가 참조하지 않는 `EFT.*` 게임 타입의 직접 사용도 감지합니다. 게임 타입을 다뤄야 하는 모드별 훅은 실제 원본 메서드와 매개변수를 조사하고 범위가 제한된 리플렉션/Harmony 인자 주입을 사용합니다. **이 사전 검사는 C# 실제 컴파일을 대체하지 않습니다.**

## GPT 작업 전용 검사 (일반 빌드와 무관)

```text
python docs/tools/verify_workflow.py documents
python docs/tools/verify_workflow.py handoff --manifest <매니페스트.json> --original <original.zip> --inventory <후보목록.json> --require-complete
```

- `documents`: 현행 매뉴얼, 경로, 링크, 저장 위치 검사
- `handoff`: 독립적으로 작성한 후보 목록과 번역·코드 연결 증거 대조
- 과거 기록/참고 파일과 GPT 조사 도구는 `docs/records/`, `docs/reference-data/`, `docs/tools/`에서 관리합니다.
- 프로젝트 내부 감사 보고서는 `docs/records/` 안에 저장합니다.
- `tests/LocaleDisplayContract`, `tests/ServerDisplayContract`, `tests/CasinoWriteContract`, `tests/WorkflowChecks`는 현재 ZIP에 없습니다. 이 테스트를 실행했다고 보고하면 안 됩니다.

**실게임 표시 확인과 C# 컴파일은 별도 검증 단계입니다.** 정적 검사 통과만으로 게임 적용 완료라고 보고하지 않습니다.

### 현재 동봉된 C# 실행 시험

`build/RuntimeContracts`는 운영 클라이언트와 같은 `net48`에서 기존 로더 소스를 직접 컴파일하는 실행 시험입니다. 번역 알고리즘 복제본을 사용하지 않으며 부모 언어 조회만 시험용 공급자로 대체합니다. 참조 DLL은 기존 `references/client/Newtonsoft.Json.dll`을 사용하고 NuGet 온라인 소스가 필요하지 않습니다. 실행 중 생기는 프로필·로케일 보고서는 고유 임시 폴더에만 만들고 종료 시 정리합니다.

- 전체 현재 번역/F12 프로필을 실제 C# 로더로 읽고 거부된 프로필·로케일 그룹이 없는지 확인합니다.
- 고정 기대값으로 한국어/한영병기/영어 왕복, 아이템·퀘스트 표시, 중복 키 후보, 대소문자 별칭, 부모 번역 보존, 원문 불일치, 검증된 원문 변형·별도 번역, 장식 보존, UI 템플릿과 F12 저장 키를 검사합니다.
- 파일별 오류 로그와 동일 오류의 반복 억제를 실행 검증합니다. Quartermaster 종료 연결은 Python의 별도 정적 회귀 검사이며 Unity 생명주기 실행 시험이 아닙니다.
- `BUILD_DISTRIBUTION.ps1`은 DLL 빌드 후 이 시험이 성공해야 패키징합니다. `docs/`는 필요하지 않으며 시험 실행파일·소스는 설치 ZIP에 들어가지 않습니다.
- 현재 배포 프로필의 모든 행을 인게임 입력으로 재생하는 시험은 아닙니다. 서버 전송·Harmony 설치·게임 UI 렌더링·원본 출력 경로 전수 조사는 별도입니다.

### 모드 업데이트 변경 후보 보고

```text
python -B docs/tools/compare_mod_versions.py --old <이전원본.zip> --new <새원본.zip> --output docs/records/work-history/<작업>/upstream-diff.json
python -B docs/tools/test_compare_mod_versions.py
```

입력은 원본 폴더 또는 ZIP입니다. ZIP의 버전별 최상위 폴더가 다르면 `--old-prefix Mod-1.0 --new-prefix Mod-1.1`처럼 조사 루트를 명시합니다. 자동으로 루트를 추측하지 않으며 제외된 파일을 보고서에 남깁니다. 출력은 `docs/records/` 아래이면서 양쪽 입력 폴더 밖이어야 합니다.

기존 `workflow_evidence.inventory`를 재사용합니다. JSON 문자열은 파일+JSON pointer로 비교하고, C# 리터럴은 파일+종류+정확한 문자열의 중복 개수로 비교합니다. 코드 앞에 줄이 추가되어 offset이 이동한 것을 전부 번역 변경으로 오인하지 않습니다. 배열 재정렬·파일 이동은 재검토 대상이며 자동 삭제나 유사도 매칭을 하지 않습니다.

보고서에는 추가/삭제/원문 변경/유지 후보, 전체 파일 해시 변경, 변경된 코드·DLL, 미해석 파일, 정확한 원문으로 찾은 기존 일반 번역/F12 참조가 들어갑니다. 같은 문구라도 코드·수치·조건이 바뀔 수 있으므로 변경 파일은 별도로 읽습니다. 메서드명·서명·호출 경로의 호환성은 자동 판정하지 않으며 `code_review_files`에서 실제 원본을 조사합니다. 프로필 참조는 다른 모드의 같은 원문도 포함할 수 있어 적용 경로의 증명이 아닙니다. 자체 로케일/계약 카탈로그는 이 참조 색인에서 제외되며 별도 검토합니다.

이 도구는 원본·번역·인계 상태를 변경하지 않습니다. 원본이 보존되는지와 분류 동작은 `test_compare_mod_versions.py`의 독립 임시 입력으로 검증합니다. 출력 수는 미번역 수나 완료율이 아닙니다.

## 기존 소스 폴더에 덮어쓴 경우

ZIP 덮어쓰기는 이전 `docs/tools/`의 빌드 파일을 삭제하지 않습니다. 일반 빌드는 이에 영향을 받지 않지만 GPT 작업 자료를 정리하려면 별도로 다음 명령을 실행합니다.

```text
python docs/tools/migrate_docs_records.py
python docs/tools/verify_workflow.py documents
```

기존 `NuGet.Offline.Config`와 구형 빌드용 검사 프로그램은 삭제하지 않고 `docs/records/legacy-imports/old-build-tools/`로 보관합니다. **빌드 CMD가 이 이관 작업을 자동 실행하지는 않습니다.**


## schema 2 실행 순서

아래 명령은 프로젝트 루트에서 실행한다. 원본은 ZIP 또는 압축 해제 폴더이며 수정하지 않는다. 출력은 docs/records/ 내부만 허용한다. Python bytecode를 남기지 않으려면 `python -B`를 사용한다.

```text
python -B docs/tools/verify_workflow.py baseline --output docs/records/work-history/task/baseline.json
python -B docs/tools/verify_workflow.py inventory --original <original.zip> --output docs/records/work-history/task/inventory.json
python -B docs/tools/verify_workflow.py prepare --inventory docs/records/work-history/task/inventory.json --baseline docs/records/work-history/task/baseline.json --output docs/records/work-history/task/handoff.json
python -B docs/tools/verify_workflow.py handoff --original <original.zip> --inventory docs/records/work-history/task/inventory.json --manifest docs/records/work-history/task/handoff.json
python -B docs/tools/verify_workflow.py handoff --original <original.zip> --inventory docs/records/work-history/task/inventory.json --manifest docs/records/work-history/task/handoff.json --require-complete
```

`prepare`는 모든 후보를 blocked, 파일/단계를 pending, 실행 결과를 not_run으로 만든다. 조사·번역·검수 후 실제 증거만 채운다. 첫 번째 handoff는 진행 기록의 정합성 확인이며 blocked를 허용한다. 마지막 명령은 미완료가 남으면 실패한다. **완료 옵션의 성공도 정적 인계 검증 완료이며 게임 적용 완료가 아니다.** build/package/game에 not_run이 있으면 그대로 보고한다. 기존 schema 1은 진행 검사만 지원하고 완료 옵션은 실패한다. 기존 번역 프로필 스키마와 빌드는 변경하지 않는다.

### 원본 재추출과 한계

- inventory는 모든 원본 파일의 SHA-256을 기록한다. JSON 문자열 값은 JSON pointer, C# 문자열 리터럴은 문자 offset으로 식별한다. ID는 상대 파일명과 locator의 SHA-256이다. 같은 문자열의 다른 출처는 합치지 않는다.
- 표시 후보를 넓게 수집하므로 내부 ID·파일명·타 언어·빈 문자열도 포함된다. 이는 모두 번역할 목록이라는 뜻이 아니다. 실제 사용 위치에 따라 non_target/source_kept/blocked로 근거를 남긴다.
- C# 추출은 전체 언어 파서가 아니다. 주석을 제외하고 일반·verbatim 리터럴을 읽으며, interpolated/raw/해석 실패 리터럴은 보류 검토 후보로 유지한다. 코드 파일은 항상 code_review다. 동적 조립·리플렉션·DLL·JSONC·Razor·JS·CSV·설정 등 자동 해석하지 못하는 파일도 unparsed 해시 목록에 남으며 파일별 조사 증거 없이는 완료할 수 없다.
- handoff는 원본에서 다시 추출하여 파일 집합·해시·후보 전체를 비교한다. 후보와 작업 기록에서 함께 삭제하거나 원본 파일이 바뀌면 실패한다. 후보 편집으로 범위를 줄이지 않는다. 사용자가 정한 제외 범위도 원본 조사 후 근거 있는 비대상으로 남긴다.
- 모든 파일에 file_reviews가 필요하다. JSON 파싱 성공은 공급 경로 조사 성공이 아니다. 동적 표시 후보가 추가로 발견되면 파일별 검토 기록에 정확한 구성 식·타입·메서드·실제 출력과 남은 범위를 기록한다. 자동 추출 범위 밖의 모든 문자열이 발견됐음을 보장하지 않는다.

### 출력 경로와 표시 규칙 검토를 연결하는 방법

`inventory`의 재추출은 **같은 추출기의 결과를 원본과 다시 비교**하는 검사다. 별도의 호출 그래프 분석이나 원본의 모든 출력 탐색을 수행하지 않는다. `route_check`도 인용·심볼·프로필/채널·검토 참조를 확인하며, 인용한 함수 사이의 실제 값 전달과 최종 표시 규칙까지 실행하여 증명하지 않는다.

- 인계 양식 B-3의 별도 출력 조사·차집합을 `survey`·`scope`·`reverse`의 증거 파일에 연결한다. 자동 추출되지 않은 경로는 해당 원본의 `file_reviews`에 생성식·소비자·작업 기록을 남긴다. 현재 `targets`는 추출 후보와 같은 ID 집합을 요구하므로 조사 경로 ID를 임의로 삽입하거나 자동 후보를 지우지 않는다.
- B-4의 규칙별 기대값·실제 출력 검토를 `translation`·`connection`·`reverse`·`regression`의 해당 증거에 연결한다. 실제 실행 수준과 미실시 사유를 남기며 `outcomes.game=not_run`을 성공으로 바꾸지 않는다.
- 이 표의 내용은 **수동 코드·출력 검토 항목**이다. 현행 검사기가 B-3/B-4의 의미·완전성을 자동 판정하거나 누락된 출력 함수를 찾아 차단한다고 주장하지 않는다. 형식 검사 통과와 별도로 검토자가 원본 호출 본문·언어 선택·최종값을 대조해야 한다.
- 조사 범위를 입증하지 못한 단계는 `pending`으로 남긴다. 정적 검토를 완료한 범위는 그 범위대로 보고하되, 알려진 미연결 경로가 있는 상태에서 `--require-complete`를 통과시키려고 증거 문구만 보완하지 않는다. 원본 소스/게임 증거가 없는 부분은 미확인으로 인계한다.

### 증거 형식

공통 파일 참조는 `{"file":"프로젝트/상대경로", "sha256":"64자리 해시"}`다. 검토 근거에는 실제 파일 내용의 `excerpt`도 넣는다. 절대 경로·상위 경로·루트 밖 링크는 허용하지 않는다. 원본 출력 코드 증거가 프로젝트 밖 ZIP 안에 있으면 필요한 원본 사본을 docs/reference-data 또는 docs/records 아래에 출처·해시와 함께 보관한다. 원본 전체를 수정하지 않는다.

검토 객체는 다음 형태다. subject_sha256은 `workflow_evidence.subject_hash(candidate, translation)`으로 산출한다. non_target 분류와 번역 행을 만들지 않는 원문 유지는 translation을 생략한 해시를 사용한다. 파일별 검토는 원본 파일 SHA-256, 버전 검토는 inventory.source_digest를 사용한다.

```json
{
  "status": "reviewed",
  "subject_sha256": "검토한 대상의 해시",
  "evidence": {
    "file": "docs/records/work-history/task/review.md",
    "sha256": "증거 파일 해시",
    "excerpt": "실제로 기록한 검토 결과의 해당 구절"
  }
}
```

해시나 reviewed 문자열만으로 사람이 실제 검토했다는 사실·내용의 타당성을 증명할 수 없다. 이 도구는 누락·변경·구조적 모순을 차단하는 보조 도구다. 의미·용어·존칭체·말투·수치 해석·후처리 조건·캐시·언어 전환은 원문과 실제 코드/실행을 이용한 검토가 필요하다. 검사 통과를 위해 사유나 증거를 만들어 넣지 않는다.

### manifest 필드

| 필드 | 필수 내용 |
|---|---|
| schema_version / source_digest | 2 / inventory의 원본 집합 해시 |
| round / previous | 양의 회차 번호 / 2회차부터 이전 인계 파일 참조; 이전 회차 번호는 정확히 1 작아야 함 |
| documents | 필수 6개 지침의 상대 경로 → 현재 파일 SHA-256; AGENTS·절차·응답전·안내서·포맷·Prompt |
| baseline / changes | 작업 시작 시 baseline 파일 참조 / 변경 경로별 before·after 해시와 evidence; 추가·삭제도 포함 |
| targets | inventory 후보와 정확히 같은 ID 집합; id/status와 아래 상태별 내용 |
| file_reviews | 원본 전체 상대 파일명 → 해당 파일 해시를 대상으로 한 검토 객체; 진행 중 pending+reason 가능 |
| stages | documents/loader/survey/scope/workload/translation/connection/reverse/regression/delivery/handoff 전부 |
| outcomes | build/package/game 각각 passed/failed+evidence 또는 not_run+reason |
| versions | csv·ledger 파일 참조, source_digest 대상 review; 번역 프로필이 연결된 경우 검사 |

각 단계는 `{"status":"passed","evidence":[인용 포함 파일 참조]}` 또는 pending+reason이다. 선행 pending 뒤의 passed를 허용하지 않는다. 완료 검사에서는 모든 단계가 passed여야 하지만 delivery의 통과는 독립 실행 결과의 기록 완료만 뜻한다. 이미 확인된 failed 실행 결과가 있으면 전체 완료도 차단한다.

baseline은 translations/config-ui/native-locales/contract-locales/src/server-src/build와 루트 프로젝트·빌드 스크립트를 보호한다. bin/obj/bytecode는 제외한다. 기존 파일 변경·추가·삭제를 changes와 정확히 대조한다. 기준 파일을 작업 후 새로 만들어 과거 정상 번역의 보존 증거로 제시하지 않는다. 이전 회차의 대상 ID는 다음 회차에서도 보존해야 한다. 원본 업데이트로 ID가 달라지는 경우 범위 변경 감사를 먼저 수행하고 완료를 보류한다.

### 후보 상태별 필드

- blocked: reason. 최종 완료에서는 실패한다.
- non_target: reason, 실제 규칙을 인용한 rule 파일 참조, 후보 해시 대상 decision_review. 로그·내부 ID·사용자 제외 범위임을 실제 조사한 기록이어야 한다.
- source_kept: reason/rule/decision_review와 실제 행 또는 원문 표시 경로 증거. 모델명·탄약명에 번역 행이 불필요하면 original_unchanged=true, route, 후보 해시 대상 meaning_review를 사용한다. 임의 미번역 분류를 허용한다는 뜻이 아니다.
- translated 및 행이 있는 source_kept: kind, key(해당 종류), evidence, classification, meaning_review, route. evidence에는 프로필 파일 해시와 정확한 행의 JSON pointer가 필요하다. locale은 `/channels/locale/0`, F12는 `/entries/0`, 값은 `/entries/0/values/0`, 분류는 `/categories/0`처럼 실제 구조를 사용한다. disabled·빈 번역·원문 불일치는 실패한다. 번역이 원문과 동일하면 translated 대신 source_kept로 기록한다.
- kind는 locale/f12/channel_row/native_locale. native_locale은 기존 PitFireTeam scalar 문자열 pointer만 지원한다. 별도 구조·동적 생성식을 지원한다고 추정하지 말고 blocked와 실제 적용 경로 검토를 남긴다.
- F12 이름/설명은 translation_field에 translation_display_name/translation_description, source_field에 source_display_name/source_description을 각각 지정한다. section/key를 함께 적으며 빈 문자열도 실제 원본이면 허용한다. 일반 행은 translation/source가 기본이다.
- classification에는 실제 display_type, 상속 match_mode(locale), 원문 정의와 비교한 review를 넣는다. pointer의 키가 원본 키와 다르면 별도의 key_mapping 검토가 필요하다.
- 퀘스트 정의에서 연결된 후보는 speaker의 role/player·issuer·narration, trader_id, field, review가 필요하다. 제공자 ID와 플레이어 발화자를 혼동하지 않는다. changeQuestMessageText처럼 자동 확정할 수 없는 화자는 blocked로 남기고 실제 표시 코드를 조사한다.
- source_variants가 있으면 variant_review에 origin=server_snapshot 또는 game_capture와 실제 증거를 남긴다. 같은 키·같은 의미의 변형이라는 기존 조건은 그대로 유지한다.

### 경로·버전·내용 검사

route는 status=static_reviewed, profile_id, channel, output/registration/loader 코드 참조와 review를 갖는다. 코드 참조에는 excerpt와 호출 또는 선언 symbol을 지정한다. 등록·로더는 기존 src/server-src 안에 있어야 한다. 주석만 있는 인용은 실패한다. 전용 채널은 근거 코드에 해당 프로필과 채널 연결도 있어야 한다. 이 검사와 별개로 **실제 호출 가능성과 실행 시점은 반드시 검토**하며 호출 그래프·Harmony 설치·게임 실행을 자동 증명했다고 보고하지 않는다.

versions는 현재 CSV의 filename/profile_id/version을 JSON 및 대장 표와 대조한다. basis, archive 또는 official_site_url, evidence_type, checked_on이 필요하다. 기존 과거 CSV의 빈 근거를 임의로 채우지 않는다. 새 작업의 대상 프로필에 대한 증거를 확보하고 기록한다. 전체 옛 프로필을 이 선택 검사 때문에 수정하지 않는다.

기존 build/locale_display.py와 build/audit_locale_integrity.py를 재사용한다. 명시적 표시 종류·자동 병기·명시적 단일 장탄수·원문/번역 중복 충돌과 변수·태그·문단을 검사한다. 모델명 숫자를 수량으로 일반화하지 않는다. 실제 괄호, 유효한 변형, F12 빈 키는 정상 시험에 포함한다. 용어·말투의 문맥 판단은 meaning_review에서 원문과 대조한다.

### 검사 도구 자체의 시험

```text
python -B docs/tools/test_workflow_evidence.py
python -B docs/tools/test_build_independence.py
python -B docs/tools/audit_workflow_examples.py --original-dir <세_원본_ZIP_폴더> --report docs/records/audits/real-mod-audit.json
```

새 시험은 임시 사본만 변경한다. 운영체제 임시 폴더를 쓸 수 없는 제한 환경에서는 TEMP/TMP를 쓰기 가능한 임시 시험 폴더로 명시하고 결과물에 임시 사본을 포함하지 않는다. 각 의도적 실패는 해당 오류 메시지가 검출되는지 검증한다. 정상 데이터 통과만으로 검출력을 인정하지 않는다.

실제 모드 감사는 ISB-Aishi-2.0.5.zip, ISB-Special-Forces-2.0.2.zip, PressurePads-1.1.3.zip과 현재 프로필을 비교한다. 코드 리터럴은 로그/내부 식별자를 포함하므로 미등록 건수 전체를 번역 누락 수로 보고하지 않는다. embedded locale의 생성 키·자체 자막 경로는 원본 코드로 추가 확인한다. 원본 ZIP과 내부 어셈블리 버전 차이를 그대로 기록한다. 과거 부분 번역 ZIP의 정체가 확인되지 않았으면 그 ZIP과 비교했다고 주장하지 않는다.


회차의 원본/사용자 범위가 명시적으로 변경되어 이전 ID가 새 원본에 없을 때만 `retired`를 사용한다. 키는 사라진 ID, 값은 `previous_target`(이전 상태·사유를 포함한 전체 객체), `reason`, 변경 근거를 인용한 `evidence`다. 이전 ID 차집합과 retired 키가 정확히 일치해야 하며 근거 없이 항목을 지우면 실패한다. 이전 미완료를 해결했다고 보고하는 필드가 아니며, 제외·삭제 경위가 남는 범위 변경 기록이다. 원본이 그대로인 항목은 후보 목록에서 제거할 수 없다.
