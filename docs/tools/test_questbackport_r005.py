"""R005 source-driven system message template and preservation tests.

Does not execute .NET/Harmony or send real game mail. Use actual C# source to
reconstruct the message and mirror ServerTextRules' .NET anchored template.
"""
import hashlib
import json
import re
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'translations/QuestBackport.json'
SOURCE = ROOT / 'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
PREFIX = '1.0-QuestBackport-0.4.0/'
EXPECTED_SOURCE_SHA = '86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e'
EXPECTED_TITLE_ROWS_SHA = 'c37245dbcae067ea510dbce4e4e84b3c05a2bb3bf03ed0b7706c21c13b28bf48'
UPSTREAM_STRING = 'Shinni\'s 1.0 QuestsBackport {newer} is out (you have {current}). Get it at {UpdateCheck.ForgeUrl}'
NOTIFICATION_URL = 'https://sp-mod.com/mod/3340/shinnis-10-questsbackport'


def literal_from_source():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECTED_SOURCE_SHA
    with ZipFile(SOURCE) as z:
        assert z.testzip() is None
        code = z.read(PREFIX + 'src/Mod.cs').decode('utf-8')
        update = z.read(PREFIX + 'src/UpdateCheck.cs').decode('utf-8')
        notice = z.read(PREFIX + 'src/LoginNoticePatch.cs').decode('utf-8')
        config = z.read(PREFIX + 'src/ModConfig.cs').decode('utf-8')
    v = re.search(r'var message\s*=\s*\$"([^"]+)";', code)
    assert v is not None and v.group(1) == UPSTREAM_STRING, 'Unexpected update notice interpolation'
    url = re.search(r'public const string ForgeUrl\s*=\s*"([^"]+)";', update)
    assert url and url.group(1) == NOTIFICATION_URL
    assert 'SendSystemMessageToPlayer(sessionId, message, null)' in notice
    assert 'Told.TryAdd(sessionId, 0)' in notice, 'Original one-time mail gate changed'
    assert 'config.CheckForUpdates' in code and 'config.NotifyInGame' in code
    assert 'CheckForUpdates { get; init; } = true' in config
    assert 'NotifyInGame { get; init; } = true' in config
    return v.group(1).replace('{UpdateCheck.ForgeUrl}', url.group(1))


def check(rule, source):
    assert rule.get('id') == 'questbackport.update.system_notice'
    assert rule.get('source') == source
    assert rule.get('match_mode') == 'template'
    assert 'trader_id' not in rule and 'translation_bilingual' not in rule
    tr = rule['translation']
    assert tr and tr != source
    tokens = re.findall(r'\{(\w+)\}', source)
    assert tokens == ['newer', 'current'] and sorted(re.findall(r'\{(\w+)\}',tr)) == sorted(tokens)
    assert source.count(NOTIFICATION_URL) == tr.count(NOTIFICATION_URL) == 1
    assert 'QuestsBackport' in tr and 'is out' not in tr and 'Get it at' not in tr
    assert not tr.endswith(' (' + source + ')')
    return tr


def replay(source, korean, newer, current, culture):
    # The .NET ServerTextRules.BuildPattern escapes fixed text, wraps every
    # placeholder in (?<pN>.+?) and anchors the pattern in template mode.
    actual = source.format(newer=newer, current=current)
    pattern = '^' + re.escape(source).replace(r'\{newer\}', r'(?P<newer>.+?)').replace(r'\{current\}', r'(?P<current>.+?)') + '$'
    match = re.fullmatch(pattern, actual, flags=re.DOTALL)
    assert match and match.group('newer') == newer and match.group('current') == current
    if culture in ('kr', 'kr-en'):
        return korean.format(**match.groupdict())
    return actual


def main():
    expected = literal_from_source()
    prof = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    assert prof['mod_id'] == 'com.shinniuwu.questsbackport' and prof['mod_version'] == '0.4.2'
    locales = prof['channels']['locale']
    actual_title_sha = hashlib.sha256(json.dumps(locales[:32],ensure_ascii=False,sort_keys=True,separators=(',', ':')).encode()).hexdigest()
    assert len(locales) >= 32 and actual_title_sha == EXPECTED_TITLE_ROWS_SHA
    rows = prof['channels']['server_messages']
    assert len(rows) == 1
    korean = check(rows[0], expected)
    root_messages = []
    for p in sorted((ROOT/'translations').glob('*.json')):
        for row in json.loads(p.read_text(encoding='utf-8-sig')).get('channels',{}).get('server_messages', []):
            root_messages.append((p.name,row))
    ids = [x['id'] for _,x in root_messages if x.get('enabled',True) and x.get('translation')]
    sources = [x['source'] for _,x in root_messages if x.get('enabled',True) and x.get('translation')]
    assert len(ids) == len(set(ids)) and len(sources) == len(set(sources)), 'Global server matcher collisions'
    assert len(root_messages) == 46, 'Unexpected active shared-message scope changed'
    assert sum(r['id']=='questbackport.update.system_notice' for _,r in root_messages)==1
    for n,c in [('0.5.0','0.4.0'),('1.0.0-rc.1','0.4.0'),('12.10','0.4.0')]:
        assert replay(expected,korean,n,c,'kr') == f"Shinni's 1.0 QuestsBackport {n} 버전이 출시되었습니다(현재 설치된 버전: {c}). 다운로드: {NOTIFICATION_URL}"
        assert replay(expected,korean,n,c,'kr-en') == replay(expected,korean,n,c,'kr')
        assert replay(expected,korean,n,c,'en') == expected.format(newer=n,current=c)
        assert replay(expected,korean,n,c,'unknown') == expected.format(newer=n,current=c)
    patterns=[expected.format(newer='0.5.0',current='0.4.0')]
    pattern = '^' + re.escape(expected).replace(r'\{newer\}', r'(?P<newer>.+?)').replace(r'\{current\}', r'(?P<current>.+?)') + '$'
    for other in [
        'Another Mod 0.5.0 is out (you have 0.4.0). Get it at '+NOTIFICATION_URL,
        "Shinni's 1.0 QuestsBackport 0.5.0 is out (you have 0.4.0). Get it at https://sp-mod.com/mod/OTHER",
        patterns[0]+' trailing text', 'prefix '+patterns[0],
        "Shinni's 1.0 QuestsBackport 0.5.0 is out (you have 0.4.0). Get it at", '',
    ]:
        assert not re.fullmatch(pattern, other, re.DOTALL), f'Unrelated text matched: {other}'
    for changed in [
        {'source': expected.replace('you have','you installed')},
        {'match_mode':'segment'},
        {'translation': korean.replace('{newer}','')},
        {'translation': korean.replace('{current}','')},
        {'translation': korean.replace(NOTIFICATION_URL,'example.invalid')},
        {'trader_id': '54cb50c76803fa8b248b4571'},
        {'id': 'other.message'},
    ]:
        bad=deepcopy(rows[0]);bad.update(changed)
        try: check(bad, expected)
        except AssertionError: continue
        raise AssertionError(f'Negative input accepted: {changed}')
    code=(ROOT/'server-src/SPT_Mod_Korean_Server/Mod.cs').read_text()
    translator=(ROOT/'server-src/SPT_Mod_Korean_Server/MessageTranslator.cs').read_text()
    server_rules=(ROOT/'server-src/SPT_Mod_Korean_Server/ServerTextRules.cs').read_text()
    assert 'nameof(MailSendService.SendSystemMessageToPlayer)' in code and 'BeforeSystemMessage' in code
    assert 'translator.TranslateServerMessage(message, CultureRegistry.Get(sessionId))' in code
    assert 'server_messages' in translator and 'serverMessageRules.Translate(source, culture)' in translator
    assert r'if (mode == "template") pattern = "\\A" + pattern + "\\z";' in server_rules
    print('PASS: original interpolated mail and ForgeUrl match, exactly one anchored template')
    print('PASS: R003 first 32 title rows preserved; unchanged R005 mail; 46 combined server rules unique')
    print('PASS: 3 version pairs x Korean/bilingual/English/unknown culture replays and 6 non-targets')
    print('PASS: 7 negative mutations rejected; native C# assembly/Harmony and SPT game NOT executed')

if __name__=='__main__':main()
