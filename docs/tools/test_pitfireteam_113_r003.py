#!/usr/bin/env python3
"""Source-backed R003 server mail coverage audit (NOT a C# or in-game test)."""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIG = 'SPT-PitFireTeam-1.1.3/'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--original', type=Path, required=True)
    args = p.parse_args()
    with zipfile.ZipFile(args.original) as z:
        def get(rel): return z.read(ORIG + rel).decode('utf-8-sig')
        code = {f: get(f) for f in (
            'server/Services/FriendlyPostRaidService.cs',
            'server/Services/FriendlyTeammateService.cs',
            'server/Services/FriendlyTeammateService.CompanionSpawns.cs',
            'server/Services/FriendlyTeammateService.RemovalDelivery.cs',
            'server/Services/FriendlyCourierTraderProfile.cs',
            'server/Services/FriendlyScavCargoService.cs',
            'server/Services/FriendlyLanguageService.cs',
            'server/Callbacks/FriendlyTeammateMatchCallbacks.cs',
            'server/PitFireTeamServerPlugin.cs',
        )}
        en = get('server/Resources/lang/en.json')
        assert '"1.1.3"' in get('server/PitFireTeamServerPlugin.cs')
    profile = json.loads((ROOT / 'translations/PIT Fireteam.json').read_text(encoding='utf-8'))
    assert profile['mod_id'] == 'pitfireteam.trader.locale' and profile['mod_version'] == '1.1.3'
    channels = profile['channels']
    assert tuple(len(channels[k]) for k in ('locale','npc_messages','server_messages')) == (5,16,17)
    all_text = '\n'.join(code.values()) + '\n' + en
    for key in ('locale', 'npc_messages', 'server_messages'):
        ids = set()
        for i, row in enumerate(channels[key]):
            ident = row.get('id',row.get('key'))
            assert ident not in ids, ('duplicate id',key,ident)
            ids.add(ident)
            if ident == 'pit.system.group-invite.missing-kit': continue
            assert row['source'] in all_text, ('not in 1.1.3 code/en.json',key,i,ident,repr(row['source']))
    mail = (ROOT / 'server-src/SPT_Mod_Korean_Server/PitFireTeamMailHooks.cs').read_text()
    translator = (ROOT / 'server-src/SPT_Mod_Korean_Server/MessageTranslator.cs').read_text()
    server_hook = (ROOT / 'server-src/SPT_Mod_Korean_Server/Mod.cs').read_text()
    assert 'SendMessageToPlayer' in mail and 'SendMessageToPlayerAsync' in mail
    assert 'GetStringMap' in mail and 'AfterSocialUiMap' in mail
    assert 'PitFireTeamMailHooks.Enable(translator, logger)' in server_hook
    assert 'SendSystemMessageToPlayer' in server_hook and 'SendUserMessageToPlayer' in server_hook
    assert 'pitSquadMessageRows.Add(row)' in translator and 'serverMessageRows.Add(row)' in translator
    assert 'SendMessageToPlayer(details)' in code['server/Services/FriendlyPostRaidService.cs']
    assert 'dialogue.Messages.Add(cloner.Clone(journal.Delivery)!)' in code['server/Services/FriendlyTeammateService.RemovalDelivery.cs']
    assert 'SendMessageToPlayerAsync(sessionId, sender, message, MessageType.UserMessage)' in code['server/Services/FriendlyPostRaidService.cs']
    assert 'mail.SendMessageToPlayer(details)' in code['server/Services/FriendlyScavCargoService.cs']
    assert 'mailSendService.SendUserMessageToPlayer(sessionId, sender, message)' in code['server/Services/FriendlyTeammateService.CompanionSpawns.cs']
    assert 'rejectionReason = $"Cannot add {GetTeammateDisplayName(preparedTeammate)} to the raid group without a proper kit.";' in code['server/Services/FriendlyTeammateService.cs']
    assert 'mailSendService.SendSystemMessageToPlayer(sessionId, rejectionReason, null)' in code['server/Callbacks/FriendlyTeammateMatchCallbacks.cs']
    row = next(r for r in channels['server_messages'] if r['id']=='pit.system.group-invite.missing-kit')
    assert row['match_mode']=='template' and row['source']=='Cannot add {0} to the raid group without a proper kit.'
    assert set(re.findall(r'\{(\d+)\}',row['source'])) == set(re.findall(r'\{(\d+)\}',row['translation'])) == {'0'}
    pat = re.compile(r'\A' + re.escape(row['source']).replace('\\{0\\}', r'(.+?)') + r'\Z',re.S)
    for name in ('Alpha', 'Team Leader 1'):
        text=f'Cannot add {name} to the raid group without a proper kit.'
        match=pat.match(text)
        assert match is not None and row['translation'].replace('{0}',match[1])==f'분대원 {name}의 장비가 갖춰지지 않아 레이드 그룹에 추가할 수 없습니다.'
    assert pat.match('Cannot add Alpha to the raid group without a proper kit') is None
    assert pat.match('Transfer from your teammate completed. Items are ready to be claimed.') is None
    # Global USER/SYSTEM text has no mod guard. Catch collisions in the combined source set.
    seen = {}
    for file in sorted((ROOT/'translations').glob('*.json')):
        doc=json.loads(file.read_text(encoding='utf-8-sig'))
        for item in doc.get('channels',{}).get('server_messages',[]):
            if item.get('enabled',True) is False or not item.get('translation'):continue
            text=item['source']
            assert text not in seen, ('global server source conflict',file,seen.get(text))
            seen[text]=str(file.name)
    print('PASS R003: 5 trader-locale + 16 NPC mail + 16 prior USER/SYSTEM literal sources + 1 exact-boundary template; source/route/static regressions passed.')
    print('LIMITATIONS: no SPT server, no C# runtime/Harmony execution, no legacy-mail migration; client-generated missing-kit text is not covered by this server rule.')

if __name__=='__main__':
    main()
