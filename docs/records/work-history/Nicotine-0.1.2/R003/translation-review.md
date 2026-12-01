# Nicotine R003 — 원문 구성식과 한국어 의미·수치 검토

원본: `docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip`의 `src/Nicotine.Server/NicotineDatabase.cs::Details/Describe`와 `src/Nicotine.Server/NicotineConfig.cs`를 직접 대조. 대상 애드온: `server-src/SPT_Mod_Korean_Server/NicotineLocales.cs`.

| 원본 생성 부분 | 한국어 대응·보존 조건 | 미확인 및 제외 |
|---|---|---|
| `Smokable: {Cigarettes} ... one per use ({SmokeSeconds} s)` | 팩당 개비 수·한 번에 한 개비·초 수치 변형 없이 한국어화 | 비정상 숫자·새 문장 구조는 원문 보존 |
| `Needs a lighter or matches...` | `RequireLighter`일 때만 장비에 라이터 또는 성냥 필요 | 라이터 실제 소지 검사 구현 변경 금지 |
| `Per cigarette: {Energy} energy, {Hydration} hydration[, {PainReliefSeconds} s of pain relief]` | signed +/−·소수 수치 보존, `PainReliefSeconds>0` 조건에 따라 진통 문구 표시 | 버프의 실제 적용량 변경 금지 |
| `Takes the edge off...` | 손 떨림·터널 시야 제거, 뇌진탕·기절 및 자극제·알코올 부작용 시간 감소, 긍정적 효과 지속시간 증가, 연속 흡연 효과 감소 | 원본 완성 문장 정확 일치에서만 번역 |
| `Nicotine rush for {Time}: {Describe(now)}` | 초/분 숫자 및 각 버프량·부호 보존, 회복 HP·에너지·수분·스트레스 저항력·주의력·지각력·지구력 등 기본 버프를 한국어화 | 모르는 SkillName·BuffType이 들어오면 전체 Nicotine 영문 suffix 유지 |
| `Then a {Time} comedown: {Describe(comedown)}` | 후유증 지속시간과 마이너스 수치 보존 | 원문 분기 없으면 출력하지 않음 |
| `One rush at a time: ...` | 동일 시간 내 반복 흡연에서 니코틴 상승 효과 중복 없음·불편감 완화만 적용 | 출력 조건을 원본과 비교 |
| `Habit-forming: ...` | 흡연량에 따른 욕구 증가, 금단 증상, 흡연 시 완화와 금연 회복 시간 | 임의 의학적 설명 추가하지 않음 |

선택 언어: 서버 `LocaleTable.Global`의 `kr`·`kr-en`만 후처리기 설치; `en`과 그 밖의 언어 무개입. 원래 한국어 아이템 설명은 앞부분 그대로 두고 `Nicotine` 영어 생성 suffix만 교체. 원본의 이름 키를 읽지 않으므로 `[원문 이름]`을 임의 생성하지 않는다. 동적 문단 끝에는 `(Nicotine)` 출처를 단일 부착. 기존 Name/ShortName/설명·모드 출처의 본래 서식에 대한 최종 게임 화면 관찰은 미실시.

원본 설정값 `Cigarettes`, `SmokeSeconds`, 에너지/수분/진통 수치, `CalmBuffSet` 설정, 버프 상세, `RequireLighter`, `Describe`, 사용자가 지정한 Packs.Ids를 변경하지 않음. `OnLoadOrder.Preload+80101` 등록 후 실제 SPT 로케일 transformer의 순서와 최종 병합 결과는 **실제 게임/서버 미검증**. C# 빌드 미실시. 현행 일반 `locale` 행의 `source`는 전체 원문 일치를 전제로 하므로 동적으로 덧붙인 문단을 허위 `source`로 등록하지 않고, 기존 애드온 서버의 모드 한정 transformer 패턴에 따라 해당 문단 생성식에 대한 전용 후처리 C#을 작성함.
