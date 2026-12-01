# R002 F9/F12 원문·의미 번역 47행 독립 대조

원본: `Client/JudgeIronSights.cs` (`JudgeViewmodel`, 중첩 `Axis`) 및 `Client/JudgeReload.cs`

| 구분 | 원문 | 번역 | 매칭 |
|---|---|---|---|
| 고정 UI | Judge Viewmodel | 더 저지 시점 조정 | exact |
| 고정 UI | Close | 닫기 | exact |
| 고정 UI | Step | 조정 간격 | exact |
| 고정 UI | Move arms with weapon | 무기에 맞춰 팔 움직이기 | exact |
| 고정 UI | Equip The Judge to edit its current pose. | 현재 자세를 조정하려면 더 저지를 장착해야 합니다. | exact |
| 고정 UI | Use custom action offset | 동작별 자세 보정 사용 | exact |
| 고정 UI | Using the current stance offset throughout this action. | 이 동작에는 현재 자세의 보정값을 그대로 적용합니다. | exact |
| 고정 UI | Reset this pose | 현재 자세 초기화 | exact |
| 고정 UI | Save offsets | 보정값 저장 | exact |
| 고정 UI | Vertical (cm) | 수직 (cm) | exact |
| 고정 UI | Horizontal (cm) | 수평 (cm) | exact |
| 고정 UI | Depth (cm) | 전후 (cm) | exact |
| 고정 UI | Pitch (deg) | 상하 회전 (도) | exact |
| 고정 UI | Yaw (deg) | 좌우 회전 (도) | exact |
| 고정 UI | Down | 아래로 | exact |
| 고정 UI | Up | 위로 | exact |
| 고정 UI | Left | 왼쪽으로 | exact |
| 고정 UI | Right | 오른쪽으로 | exact |
| 고정 UI | Back | 뒤로 | exact |
| 고정 UI | Forward | 앞으로 | exact |
| 고정 UI | Muzzle down | 총구 내리기 | exact |
| 고정 UI | Muzzle up | 총구 올리기 | exact |
| 고정 UI | Turn left | 왼쪽으로 회전 | exact |
| 고정 UI | Turn right | 오른쪽으로 회전 | exact |
| 조립형 UI | Current pose: {pose} | 현재 자세: {pose} | template |
| 조립형 UI | Saved {pose} | {pose} 보정값 저장됨 | template |
| 자세/동작명 | Standing | 서 있는 자세 | exact |
| 자세/동작명 | Standing ADS | 서서 조준 | exact |
| 자세/동작명 | Crouched | 앉은 자세 | exact |
| 자세/동작명 | Crouched ADS | 앉아서 조준 | exact |
| 자세/동작명 | Prone | 엎드린 자세 | exact |
| 자세/동작명 | Prone ADS | 엎드려 조준 | exact |
| 자세/동작명 | Sprint | 전력 질주 | exact |
| 자세/동작명 | Standing Optic ADS | 서서 광학 조준 | exact |
| 자세/동작명 | Crouched Optic ADS | 앉아서 광학 조준 | exact |
| 자세/동작명 | Prone Optic ADS | 엎드려 광학 조준 | exact |
| 자세/동작명 | Draw | 무기 꺼내기 | exact |
| 자세/동작명 | Holster | 무기 집어넣기 | exact |
| 자세/동작명 | Inspect | 무기 살펴보기 | exact |
| 자세/동작명 | Check chamber | 약실 확인 | exact |
| 자세/동작명 | Check cylinder | 실린더 확인 | exact |
| 자세/동작명 | Check fire mode | 사격 모드 확인 | exact |
| 자세/동작명 | Fire | 격발 | exact |
| 자세/동작명 | Fire ADS | 조준 사격 | exact |
| 자세/동작명 | Inventory | 인벤토리 | exact |
| 자세/동작명 | Full reload | 전체 재장전 | exact |
| 자세/동작명 | Single reload | 한 발씩 재장전 | exact |

원본 소스에 없는 설정 키·자세 ID를 만들지 않았습니다. UI 번역 47개는 24개 고정 문구, 2개 템플릿, 19개 상태·자세 이름 및 2개 추가 재장전 동작 이름으로 구성됩니다. 기존 57개 아이템 로케일은 유지합니다.

## 제외
- F9 열기/닫기 단축키, F12 숨김 `Judge Pose - {pose}` 내부 ConfigDefinition, `steps`, 방향 조정·저장값 및 원본 상인·서버 데이터는 번역하지 않았습니다.
- 최종 프리셋 두 이름은 아직 원본의 `Preset.Name` 별도 필드 소비 경로가 확인되지 않아 R001 보류를 유지합니다.
