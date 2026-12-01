#!/usr/bin/env python3
"""Nicotine 0.1.2 R004: original candidate audit and explicit static route checks.

This tool deliberately does NOT claim to run a .NET client/server or verify UI.
It consumes the original 0.1.2 inventory and preserves existing R003 decisions.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip'
PREVIOUS = ROOT / 'docs/records/work-history/Nicotine-0.1.2/R003'
CURRENT = ROOT / 'docs/records/work-history/Nicotine-0.1.2/R004'
FILE_PREFIX = 'nicotine_spt-0.1.2/src/'


def load(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def source_file(archive: zipfile.ZipFile, name: str) -> str:
    return archive.read(name).decode('utf-8-sig')


def categorize(candidate: dict, previous: dict, by_file_position: int) -> tuple[str, str, str]:
    if previous['status'] == 'translated':
        return 'translated_static', 'R001/R002 원본과 프로필 대조(이전 schema2 기록 유지)', 'R001/R002 프로필; 인게임 미검증'
    filename = candidate['file'].split('/')[-1]
    src = candidate['source']
    if filename == 'LighterRule.cs' and src == 'No lighter':
        return 'callback_unverified', 'Result<IMedsController> 오류 데이터로 콜백에 전달, NotificationManager를 통하지 않음', '실제 UI 오류 표시/후속 소비자가 원본에 없어 미확인; 내부값 유지'
    if filename == 'PackEffects.cs' and src in {'sec', 'USE TIME'}:
        return 'game_localized_value', 'FoodDrink attribute 표시에서 게임의 .Localized()를 호출하며 원문은 조회 키', '게임 한국어 로케일 실제값 미검증; 변경 금지'
    if filename == 'NicotineDatabase.cs' and 8 <= by_file_position <= 39:
        return 'dynamic_item_description', 'Details/Describe/Time/Signed에서 서버 로케일용 동적 설명 생성', 'R003 NicotineLocales.cs 정적 후처리; 설정/런타임 분기 미확인'
    if filename == 'NicotineDatabase.cs' and by_file_position == 7:
        return 'locale_key', '등록 대상 로케일 사전 키 템플릿, 아이템 UI 설명의 식별값', 'ID/키를 번역하지 않음; 설명 본문은 R003 처리'
    if filename == 'NicotinePlugin.cs' and src == 'General':
        return 'f12_category', 'Config.Bind 분류 키 원본; 동일 분류 반복 사용', 'R002 설정 분류 프로필에서 한국어 표시 검증 대상; 런타임 미검증'
    if filename == 'NicotinePlugin.cs' and src in {'Enabled', 'Notifications', 'Smoke info', 'Look down while smoking'}:
        return 'f12_key', 'Config.Bind 설정 저장 키 원본', 'R002 프로필에서 표시명을 분리; 내부 키 변경 금지'
    if filename == 'NicotinePlugin.cs' and ('Head Bobbing' in src or 'edge of the screen' in src):
        return 'f12_description_fragment', 'C# 연속 리터럴 연결로 완성되는 F12 설정 설명의 중간 조각', 'R002 profile 전체 설명을 대조했으며 조각을 개별 UI 문장으로 번역하지 않음'
    if filename == 'NicotinePlugin.cs':
        return 'plugin_metadata_or_diagnostic', 'BepInPlugin 메타데이터 또는 시작 로그(문장 조각 포함)', 'F12 설정값/문구는 R002 분류로 별도 검토'
    if filename in {'Addiction.cs', 'Backend.cs', 'SmokeEvents.cs'}:
        return 'internal_diagnostic', 'LogInfo/LogWarning/LogError 또는 그 메시지 구성에서만 사용', '게임 화면 출력 경로 아님'
    if filename == 'CigaretteVisuals.cs':
        return 'internal_asset_or_diagnostic', '애니메이션/본/셰이더/자산 식별자 또는 디버그 로그 메시지 조각', '플레이어용 텍스트 공급 경로 아님'
    if filename == 'LighterRule.cs':
        return 'internal_api_or_diagnostic', 'Proceed 메서드명 또는 패치 대상 로깅의 구성 문자열', '일반 알림 문구는 R001에서 별도 처리'
    if filename == 'NicotineDatabase.cs':
        return 'internal_data_or_diagnostic', '템플릿/효과 타입/숫자 포맷/로깅 또는 로케일 조립 내부 제어', '표시 본문은 R003 번역기에서만 처리; 내부값 변경 금지'
    if filename == 'NicotineConfig.cs':
        return 'internal_config', '서버 설정의 효과 타입·스킬명·아이템 ID·버프 키 등 구조적 값', '알림 메시지는 R001에서 별도 추출·번역'
    if filename == 'Models.cs':
        return 'internal_config', '클라이언트 서버 상태 직렬화 키·버프 키·타입 ID·기본 옵션', '알림 메시지는 R001에서 별도 처리'
    if filename in {'NicotineContext.cs','NicotineStore.cs','NicotineRouter.cs','NicotineMetadata.cs'}:
        return 'internal_routing_data_or_diagnostic', 'JSON 파일/상태 키·라우트·메타데이터·서버 로그', '내부 식별자 또는 기록용 텍스트이므로 번역 제외'
    if filename in {'ObservedSmoke.cs','Relief.cs','SmokePatch.cs'}:
        return 'internal_enum_or_animation', '애니메이션 상태명·건강 효과 enum·매칭 제어', '게임 UI 출력 문구가 아닌 내부값'
    if filename == 'PackEffects.cs':
        return 'internal_attribute', '속성 표시 숫자 포맷·조합·빈 문자', '기본 게임 속성 조회 결과 유지'
    return 'unclassified', '추가 수동 조사 필요', '보류'


def audit():
    original = ORIGINAL.read_bytes()
    assert hashlib.sha256(original).hexdigest() == '8918b4237b256f4d98dab9c0eccc98c26d0d4e61d7f3e0f4bbe507ff31bacfd4', 'original archive differs'
    inventory = load(PREVIOUS / 'inventory.json')
    previous = load(PREVIOUS / 'handoff.json')
    assert len(inventory['files']) == 23
    assert len(inventory['candidates']) == 339
    prev_by_id = {t['id']: t for t in previous['targets']}
    assert len(prev_by_id) == 339
    assert set(prev_by_id) == {c['id'] for c in inventory['candidates']}
    count_by_file = defaultdict(int)
    counters = Counter()
    rows = []
    with zipfile.ZipFile(ORIGINAL) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) >= set(inventory['files'])
        for fname, info in inventory['files'].items():
            # The inventory files' byte hashes are re-verified against the physical source.
            data = archive.read(fname)
            assert hashlib.sha256(data).hexdigest() == info['sha256'], fname
        for candidate in inventory['candidates']:
            filename = candidate['file']
            position = count_by_file[filename]
            count_by_file[filename] += 1
            status, reason, scope = categorize(candidate, prev_by_id[candidate['id']], position)
            assert status != 'unclassified', (filename, position)
            counters[status] += 1
            rows.append({
                'candidate_id': candidate['id'], 'source_file': filename,
                'original_locator': candidate['locator'], 'kind': candidate['kind'],
                'source_literal': candidate['source'], 'r003_schema2': prev_by_id[candidate['id']]['status'],
                'r004_static_category': status, 'source_role': reason,
                'coverage_or_gap': scope,
            })
    assert counters['translated_static'] == 28, counters
    assert counters['callback_unverified'] == 1
    assert counters['dynamic_item_description'] == 32
    assert counters['game_localized_value'] == 3
    CURRENT.mkdir(parents=True, exist_ok=True)
    with (CURRENT / 'candidate-audit.csv').open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (CURRENT / 'candidate-categories.json').write_text(json.dumps({
        'archive_sha256': hashlib.sha256(original).hexdigest(),
        'inventory_count': len(rows), 'original_file_count': len(inventory['files']),
        'categories': dict(sorted(counters.items())),
        'limitations': ['.NET build not executed', 'SPT runtime/game not executed',
                        'callback error UI downstream unknown', 'server locale ordering and real values unverified'],
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return counters


def check_paths():
    def original(name):
        with zipfile.ZipFile(ORIGINAL) as archive:
            return source_file(archive, FILE_PREFIX + name)
    addon = (ROOT / 'src/DisplayHooks.cs').read_text(encoding='utf-8')
    profile = load(ROOT / 'translations/Nicotine.json')
    f12 = load(ROOT / 'config-ui/com.nicotine.client.json')
    server = (ROOT / 'server-src/SPT_Mod_Korean_Server/NicotineLocales.cs').read_text(encoding='utf-8')
    addiction = original('Nicotine.Client/Addiction.cs')
    config = original('Nicotine.Server/NicotineConfig.cs')
    lighter = original('Nicotine.Client/LighterRule.cs')
    database = original('Nicotine.Server/NicotineDatabase.cs')
    plugin = original('Nicotine.Client/NicotinePlugin.cs')
    pack_effects = original('Nicotine.Client/PackEffects.cs')
    assert '["com.nicotine.client"] = "Nicotine"' in addon
    assert 'FindCallingPluginProfile()' in addon
    assert 'profiles.Translate(profile, "notifications", input, culture)' in addon
    assert 'DisplayMessageNotification(message' in addiction
    assert 'Notify(pick.Message, true)' in addiction
    assert 'DisplayMessageNotification("You need a lighter or matches to smoke."' in lighter
    assert 'callback?.Invoke(new Result<IMedsController>(null, "No lighter"))' in lighter
    assert 'No lighter' not in str(profile['channels']['notifications'])
    assert len(profile['channels']['notifications']) == 17
    assert profile['mod_version'] == f12['mod_version'] == '0.1.2'
    assert len(f12['entries']) == 4
    assert 'attribute.StringValue = () => time + "sec".Localized()' in pack_effects
    assert '"USE TIME".Localized()' in pack_effects
    assert 'LocaleTable localeTable' in server
    assert 'OnLoadOrder.Preload + 80101' in server and 'OnLoadOrder.Preload + 80100' in database
    assert 'locale.AddTransformer(values =>' in server
    assert 'language.AddTransformer(strings =>' in database
    assert 'if (!IsKorean(culture)) continue;' in server
    assert 'if (config.Packs.Describe)' in database
    assert 'if (TryGet(packs, "describe"' in server
    assert 'string.Equals(mod.ModMetadata.Version.ToString(), ModVersion' in server
    assert 'if (!TryTranslateDescription(existing, out var korean)' in server
    assert 'if (i != lines.Length - 1 || lines[i] != Habit)' in server
    assert 'if (!TryTranslateBuff(buff, out var text)) return false;' in server
    assert 'TryReadPacks(Path.Combine(Path.GetDirectoryName(original.Location)!, "config.json")' in server
    assert '"Comes from"' not in server # Reject a claim that this code changes item attribution model.
    assert 'private static void Notify(string message, bool important)' in addiction
    assert 'Config.Bind("General", "Look down while smoking"' in plugin
    assert 'new RouteAction<EmptyRequestData>("/nicotine/state"' in original('Nicotine.Server/NicotineRouter.cs')
    # Dynamic source is a literal or variable only at its actual consumer, never a fake locale exact row.
    assert not any('Smokable:' in str(row) for row in profile['channels']['notifications'])
    assert 'new Result<IMedsController>(null, "No lighter")' in lighter
    # The single default item title cannot be hard-coded: the original supports config.Packs.Ids.
    assert 'foreach (var id in config.Packs.Ids)' in database
    assert 'foreach (var id in ids)' in server
    assert 'string.Equals(existing, korean' in server
    # independent route sources for dynamic notification and configured withdrawal effects
    assert 'Notify($"{left} left in the pack · addiction {_state.Addiction:0}%"' in addiction
    assert 'public string? Message' in config
    assert any(r['match_mode'] == 'regex_segment' for r in profile['channels']['notifications'])
    assert 'var language' not in server # No new language state change.


def main():
    counts = audit()
    check_paths()
    print('PASS: original ZIP integrity / 23 files / 339 candidate-ID inventory with category matrix: ', dict(sorted(counts.items())))
    print('PASS: R001/R002 notification + F12 static route; R003 server optional adapter; base-game localized attribute, No lighter callback distinguished')
    print('LIMIT: original game/Spt SDK not executed; source-only validation')

if __name__ == '__main__':
    main()
