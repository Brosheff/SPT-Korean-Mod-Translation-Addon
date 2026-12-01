# Nicotine R002 F12 원문별 의미·문체 검토

| 식별 키 | 실제 원문 표시명 및 설명 | 한국어 표시명 및 설명 | 의미·보존 검토 |
|---|---|---|---|
| 분류 | `General` | `일반` | 한 분류를 네 설정에 공유하며 ConfigDefinition.Section은 원문 그대로 보존 |
| `Enabled` | `Enabled` / `Track addiction and withdrawal. One cigarette per use always applies.` | `중독 추적 활성화` / `중독과 금단 증상을 추적합니다. 이 설정과 관계없이 사용할 때마다 담배 한 개비의 효과는 적용됩니다.` | 중독/금단 추적과 흡연 1회 효과가 별개인 점 보존. true 값 불변 |
| `Notifications` | `Notifications` / `Craving, withdrawal and milestone messages.` | `알림 표시` / `흡연 욕구, 금단 증상 및 중독 단계에 관한 알림을 표시합니다.` | 시스템 알림 표시 여부이며 서버 메시지 내용은 변경하지 않음 |
| `Smoke info` | `Smoke info` / `After each cigarette, show what's left in the pack and your addiction.` | `흡연 정보 표시` / `담배를 한 개비 피울 때마다 팩에 남은 개비 수와 중독도를 표시합니다.` | 남은 개비/중독도 두 정보, 표시 시점 유지 |
| `Look down while smoking` | `Look down while smoking` / `The view dips to the lighter's flame while lighting up, and a little with each drag, whatever your Head Bobbing setting. The game scales these camera moves by Head Bobbing; at its lowest (0.2) the lighting happens at the bottom edge of the screen.` | `흡연 중 시선 내리기` / `불을 붙일 때 시선이 라이터 불꽃 쪽으로 내려가고, 담배를 한 모금 빨 때마다 조금씩 내려갑니다. 머리 흔들림(Head Bobbing) 설정값에 관계없이 동작하지만, 카메라 움직임의 크기는 이 설정값에 따라 조정됩니다. 최저값(0.2)에서는 화면 하단 가장자리에서 불을 붙이는 동작이 나타납니다.` | 연결된 C# 3개 문자열을 최종 하나로 비교. 원본의 두 문장 의미/카메라 배율/하한 0.2와 화면 가장자리 보존 |

검증 범위: 사용자 제공 0.1.2 C# `Config.Bind` 원문·설명과 `config-ui` 작성본의 정확성, 한국어 문체 및 원문 분기 의미 검토. 인게임 화면 표시·언어 전환 및 실제 C# 동작은 미검증.
