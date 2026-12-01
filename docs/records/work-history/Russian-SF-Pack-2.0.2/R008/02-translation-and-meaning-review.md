# R008 — 설치본 5종/15필드 번역 근거·의미 검수

## 직접 대조한 원본

`Russian-SF-Pack_4.1.zip`의 `SPT_Runtime/user/mods/Russian-SF-Pack/db/CustomItems/{Zenitco_bullpup_AKM.json,ORSIS_127x99.json}`와 `translations/Russian Special Forces Pack.json`의 실제 각 행을 대조했습니다. 127종 전체의 Name/ShortName/Description 381필드 대조표는 `R008-installed-item-field-audit.csv`입니다. 이 표는 기계적인 ID·원문·번역 연결 증거로, 영어 원문과 한국어 의미를 별도로 대조했습니다.

| 아이템 ID | 원문 이름 | 한국어 이름 | ShortName 처리 | Description 의미 검토 |
|---|---|---|---|---|
| `6ad913af9ee4fbeeff282af6` | Kalashnikov AKM Zenitco Gen.4 Bullpup 7.62x39 assault rifle | 칼라시니코프 AKM 제니트코 4세대 불펍 7.62x39 돌격소총 | `AKM Zenitco Gen.4` → `AKM 제니트코 4세대` | AKM 풀네임·1959년 소련군 채택·AK와의 설계 차이(명중률·사거리·무게·개머리판·방아쇠·해머 지연·총구 보정기)·BEAR 대원 요청에 따른 제니트코 키트 제작 모두 반영. 7.62x39mm, BEAR 표기 유지. |
| `6ad9cb71e350ab527ce32108` | Magpul MBUS Pro flip-up rear sight | 맥풀 MBUS Pro 접이식 후방 가늠자 | `PRO RS` → `PRO 가늠자` | 강철 구조·신뢰성·풍향(좌우) 조절·작은 외형·신속 조절·설정 위치 고정·가늠구멍 2종·근거리/저조도/장거리 전환 반영. 모델명 MBUS Pro 보존. |
| `6ad9cccde350ab527ce32392` | Zenitco Gen.4 rail Extension | 제니트코 4세대 연장 레일 | `Gen.4` → `4세대` | 전술 장비 장착·Basis 인터페이스·제니트 제조 모두 반영. 원본의 브랜드 표기 `Zenitco`/`Zenit` 차이를 임의로 동일화하지 않음. |
| `6adb75675bc8bf824e4d83e0` | AK Zenitco Gen.4 7.62x39 Muzzle Brake | AK 제니트코 4세대 7.62x39 총구제퇴기 | `Gen.4` → `4세대` | 7.62x39 AK 계열 호환·반동 저감·총구 앙등 억제·24x1.5mm 나사산 및 `©Zenit` 기호 반영. |
| `6ac3ca10ed92b51f69b6b97b` | ORSIS 12.7 .50 BMG 24 inch barrel | 오르시스 12.7 .50 BMG 24인치 총열 | `ORSIS 24"` → `ORSIS 24인치` | 오르시스 12.7 소총 전용 24인치 총열이라는 원문의 사용 대상과 규격 반영. |

## 적용 규칙과 제한

- 추가한 15행은 설치본 `locales.en` 값과 바이트 단위 동일한 `source`를 사용합니다. 5개 ID를 각각 `Name`, `ShortName`, `Description`로 분리했습니다.
- Name의 `item_decorated`/ShortName의 `exact`와 `display_type=default`/Description의 `exact`는 기존 동일 프로필의 키별 적용 구조를 그대로 따릅니다.
- 아이템 이름의 한영병기와 설명 머리말 `[영어 이름]` 및 모드명 `(Russian Special Forces Pack)`을 번역 문자열에 수동 삽입하지 않았습니다. 사용자 언어별 표시는 기존 공통 로더가 처리합니다.
- 이전 366행, VKS/VSK의 `source_variants`, SVCh 기존 ID는 수정하지 않았습니다. 기존 ORSIS ID가 SVCh와 충돌했던 **이전 원본**의 회귀 결과는 역사적 증거로 보존합니다.
- 원문에 비해 의미가 지나치게 늘어나는 각색, 미확인 제작사 의도 추가, 가격·통계·성능 수치 수정은 하지 않았습니다.
- 최신 설치 DLL은 소스가 없어 메서드 본문을 직접 대조할 수 없습니다. 이 검토는 설치본 영어 로케일 JSON과 애드온 정적 번역 매칭을 입증할 뿐 WTT 등록/인게임 한국어 표시를 입증하지 않습니다.
