# Nicotine 0.1.2 R001 알림 문장별 의미 검토

검토 범위: 알림 원문 16개(정확 매칭) 및 변수형 1개(정규식). 실제 인게임 화면 관찰은 하지 못함.

| 번역 ID | 영어 원문 | 한국어 본문 | 검토 메모 |
|---|---|---|---|
| `withdrawal_restless` | `You're getting restless. You need a smoke.` | 초조해집니다. 담배가 필요합니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_stomach` | `Your stomach churns.` | 속이 메스껍습니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_shakes` | `Your hands won't stop shaking.` | 손이 계속 떨립니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_breath` | `You're short of breath.` | 숨이 가쁩니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_headache` | `A pounding headache sets in.` | 머리가 지끈거리기 시작합니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_shakes_severe` | `The shakes are getting worse.` | 떨림이 점점 심해집니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_vision` | `Your vision narrows.` | 시야가 좁아집니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_dizziness` | `A wave of dizziness hits you.` | 갑자기 어지러움이 밀려옵니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `withdrawal_sick` | `You feel sick to your core.` | 속이 심하게 메스껍습니다. | 서버 기본 설정에 있는 금단 증상 알림; 사용자 커스텀 문구는 변경하지 않음 |
| `overdo_cough` | `Too many, too fast. You can't stop coughing.` | 짧은 시간에 너무 많이 피웠습니다. 기침이 멈추지 않습니다. | 원본 중독·흡연·라이터 경고 문맥 확인 |
| `milestone_25` | `Smoking is becoming a habit.` | 흡연이 습관으로 자리 잡기 시작합니다. | 원본 중독·흡연·라이터 경고 문맥 확인 |
| `milestone_50` | `You're hooked.` | 담배에 중독되고 있습니다. | 원본 중독·흡연·라이터 경고 문맥 확인 |
| `milestone_75` | `You can't go long without a smoke any more.` | 이제 담배 없이는 오래 버티기 어렵습니다. | 원본 중독·흡연·라이터 경고 문맥 확인 |
| `craving_notice` | `You're craving a cigarette.` | 담배가 간절해집니다. | 원본 중독·흡연·라이터 경고 문맥 확인 |
| `craving_relief` | `That hits the spot.` | 이제 좀 살 것 같습니다. | 원본 중독·흡연·라이터 경고 문맥 확인 |
| `lighter_required` | `You need a lighter or matches to smoke.` | 담배를 피우려면 라이터나 성냥이 필요합니다. | 원본 중독·흡연·라이터 경고 문맥 확인 |
| `smoke_info` | `\A(?<left>\d+) left in the pack · addiction (?<addiction>\d+)%\z` | 담배 {left}개비 남음 · 중독도 {addiction}% | 동적 숫자 캡처 2개를 그대로 보존 |

정적 검사 범위: 원본 코드가 인수로 넘기는 문자열과 프로필 `source` 일치, 수치·공백·마침표 보존 검토. 실제 의미·문체의 인게임 수용 여부는 미확인.
라이터의 내부 실패값 `No lighter`는 UI 경고가 아니므로 R001 알림 17종에 산입하지 않았으며, 표시 여부 별도 조사 보류.
원본의 애니메이션·버프·상태 저장·알림 아이콘/시간을 변경하지 않았음.
