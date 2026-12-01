"""Source-backed PitFireTeam mail regression; not a C# build or in-game test.

Run with --original pointing to the user-supplied SPT-PitFireTeam-1.1.0.zip.
All sources are derived independently from the actual original code and lang file.
"""
import argparse
import io
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COURIER = '67d3a28a3d6f4f7dbd09ed13'
FENCE = '579dc571d53a0658a154fbec'


def read(z, suffix):
    names = [x for x in z.namelist() if x.endswith(suffix)]
    assert len(names) == 1, (suffix, names)
    return z.read(names[0]).decode('utf-8-sig')


def arrays(text, field):
    match = re.search(r'private static readonly string\[\] ' + re.escape(field) + r'\s*=\s*\[(.*?)\];', text, re.S)
    assert match, field
    return re.findall(r'"((?:[^"\\]|\\.)*)"', match[1])


def translate(text, rows):
    result = text
    for row in rows:
        s = row['source']
        if row['match_mode'] == 'exact' and result == s:
            result = row['translation']
        elif row['match_mode'] == 'segment' and s in result:
            result = result.replace(s, row['translation'])
        elif row['match_mode'] == 'template':
            if '{0}' not in s: raise AssertionError('unknown template')
            a,b = s.split('{0}')
            m = re.fullmatch(re.escape(a) + '(.+?)' + re.escape(b), result, re.S)
            if m: result = row['translation'].replace('{0}', m[1])
    return result


def run(original):
    with zipfile.ZipFile(original) as z:
        src = read(z, '/server/Services/FriendlyPostRaidService.cs')
        removal = read(z, '/server/Services/FriendlyTeammateService.RemovalDelivery.cs')
        teammates = read(z, '/server/Services/FriendlyTeammateService.cs')
        cargo = read(z, '/server/Services/FriendlyScavCargoService.cs')
        lang = read(z, '/server/Services/FriendlyLanguageService.cs')
        courier_code = read(z, '/server/Services/FriendlyCourierTraderProfile.cs')
        en = json.loads(read(z, '/server/Resources/lang/en.json'))
    profile = json.loads((ROOT/'translations/PIT Fireteam.json').read_text('utf-8-sig'))
    assert profile['mod_id'] == 'pitfireteam.trader.locale' and profile['mod_version'] == '1.1.0'
    assert 'CourierTraderIdValue = "' + COURIER + '"' in courier_code
    npc = profile['channels']['npc_messages']
    user = profile['channels']['server_messages']
    assert len(npc) == 16 and len(user) == 16
    assert len({r['id'] for r in npc+user}) == 32
    assert len({(r['trader_id'],r['source']) for r in npc}) == len(npc)
    assert all(r['match_mode'] in ('exact','segment') and r['trader_id'] in (COURIER,FENCE) for r in npc)
    assert all(r['match_mode'] in ('exact','template') and not r.get('trader_id') for r in user)

    # Check the original executable call chain, not merely strings in the JSON.
    assert 'MessageText = PickRandom(ReturnItemsMessages)' in src
    assert 'mailSendService.SendMessageToPlayer(details)' in src
    assert 'SendMessageToPlayerAsync(sessionId, sender, message, MessageType.UserMessage)' in src
    assert 'MessageText = "Teammate\'s previous kit is ready for pickup."' in teammates
    assert 'GetStringMap(sessionId, "socialUi")' in removal
    assert 'journal.Delivery = new Message' in removal and 'Text = text' in removal
    assert 'dialogue.Messages.Add(cloner.Clone(journal.Delivery)!)' in removal
    assert 'MessageText = language.GetStringArray(sessionId,' in cargo
    assert 'GetSessionLanguage(sessionId)' in lang and 'sessionLocales.TryGetValue(sessionId.ToString()' in lang

    for key,group in [('ReturnItemsMessages','courier.return'),('TeamEscapedMessages','user.team'),
                      ('TeamSomeEscapedMessages','user.partial'),('FriendlyEscapedMessages','user.friendly')]:
        originals=arrays(src,key)
        target = npc if key == 'ReturnItemsMessages' else user
        rows=[r for r in target if r['id'].startswith('pit.mail.courier.return.') if key=='ReturnItemsMessages'] if key=='ReturnItemsMessages' else [r for r in target if r['id'].startswith('pit.'+group+'.')]
        assert len(originals)==len(rows),(key,len(originals),len(rows))
        assert [r['source'] for r in rows]==originals,(key,originals)
        for r in rows:
            assert translate(r['source'].replace('{0}','Alpha'),target)!=r['source'].replace('{0}','Alpha')
    assert translate("Your items are attached. Select 'Receive all' to collect them.",npc).startswith('아이템을 첨부')
    assert translate('Equipment from the removed teammate is ready for pickup.', npc) == '제거된 분대원의 장비를 수령할 수 있습니다.'
    assert translate("Teammate's previous kit is ready for pickup.",npc) == '분대원의 이전 장비를 수령할 수 있습니다.'
    for key in ('scavCargoReturn','scavTransitFarewell'):
        assert any(r['source'] == en[key][0] and r['trader_id']==FENCE for r in npc)
    for key in ('traitorKillMessages','jerkKillMessages'):
        for s in en[key]: assert any(r['source']==s for r in user)

    # The original language file's English fragments are composed before courier sending.
    assert all(any(r['source'] == text and r['match_mode']=='segment' for r in npc)
               for text in ('Post-raid squad report:','Made it out: ','Lost: ','Extract route: '))
    assert 'Post-raid squad report:' in en['deathEscape']['Report']
    assert translate('Post-raid squad report:\nMade it out: A\nLost: B', npc) == '레이드 종료 분대 보고:\n탈출 성공: A\n손실: B'
    assert 'A' in translate("Well it's a shame about A, but at least the rest of us made it.",user)
    assert 'English unrelated text' == translate('English unrelated text', npc+user)
    assert '이미 한국어' == translate('이미 한국어',npc+user)

    # Check each actual add-on registration target and its callback/body.
    hooks = (ROOT/'server-src/SPT_Mod_Korean_Server/PitFireTeamMailHooks.cs').read_text()
    mod = (ROOT/'server-src/SPT_Mod_Korean_Server/Mod.cs').read_text()
    trans = (ROOT/'server-src/SPT_Mod_Korean_Server/MessageTranslator.cs').read_text()
    assert 'PitFireTeamMailHooks.Enable(translator, logger);' in mod
    for anchor in ('SendMessageToPlayer', 'AfterSocialUiMap', 'BeforeCourierDelivery',
                   'BeforeSquadNotification', 'GetStringMap', 'SendMessageToPlayerAsync',
                   'CultureRegistry.Get(', 'translator.TranslatePitSquadMessage'):
        assert anchor in hooks,anchor
    assert 'nameof(MailSendService.SendMessageToPlayer)' in hooks
    assert 'string.Equals(__0.Trader, CourierTraderId' in hooks
    assert 'string.Equals(__0.Trader, FenceTraderId' in hooks
    assert 'new Dictionary<string, string>(__result, __result.Comparer)' in hooks
    assert 'new SendMessageDetails' not in hooks and 'journal.Delivery =' not in hooks  # no synthesized or persisted mail
    assert 'this.pitSquadMessageRules = pitSquadMessageRules;' in trans
    assert 'serverMessageRows.Add(row)' in trans and 'pitSquadMessageRows.Add(row)' in trans
    assert 'new ServerTextRules(pitSquadMessageRows)' in trans
    print('PASS: 6 original randomized courier variants, deletion/previous kit and 2 Fence mail variants')
    print('PASS: 3+2+3 team exit variants, 8 combat-relationship messages, and report fragments')
    print('PASS: source-to-add-on path anchors; English/unrelated/Korean unchanged in simulation')
    print('NOT TESTED: actual Harmony signature and runtime application; existing saved messages remain unmodified')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',type=Path,required=True)
    run(parser.parse_args().original)
