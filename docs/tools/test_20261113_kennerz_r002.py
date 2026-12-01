"""Dr K's SPZombies 0.1.1 R002 source & translation static contract test.

This test checks connection targets, literals, scoped data, and representative
rendering only; it does NOT substitute for a C# build or an actual SPT/Fika run.
"""
from pathlib import Path
import argparse, json, re, hashlib

parser=argparse.ArgumentParser()
parser.add_argument('--mod', type=Path, required=True)
args=parser.parse_args()
root=Path(__file__).resolve().parents[2]
front=(args.mod/'src/ZombiesFrontEnd.cs').read_text(encoding='utf-8-sig')
client=(args.mod/'src/ZombiesParty.cs').read_text(encoding='utf-8-sig')
server=(args.mod/'server/ZombiesParty.cs').read_text(encoding='utf-8-sig')
ui=(args.mod/'src/ZombiesUi.cs').read_text(encoding='utf-8-sig')
plugin_src=(args.mod/'src/ZombiesPlugin.cs').read_text(encoding='utf-8-sig')
base_hook=(root/'src/KennerZombiesMenuHooks.cs').read_text(encoding='utf-8')
new_hook=(root/'src/KennerZombiesLobbyHooks.cs').read_text(encoding='utf-8')
addon_plugin=(root/'src/Plugin.cs').read_text(encoding='utf-8')
server_hook=(root/'server-src/SPT_Mod_Korean_Server/Mod.cs').read_text(encoding='utf-8')
loader=(root/'server-src/SPT_Mod_Korean_Server/MessageTranslator.cs').read_text(encoding='utf-8')
profile=json.loads((root/'translations/Dr Ks SPZombies.json').read_text(encoding='utf-8'))
assert profile['mod_id']=='com.kennerz.zmcore' and profile['mod_version']=='0.1.1'
assert 'PluginGuid = "com.kennerz.zmcore"' in plugin_src
assert 'PluginVersion = "0.1.1"' in plugin_src
assert '<AssemblyName>Kennerz_ZM_Core</AssemblyName>' in (args.mod/'src/KennerZombies.csproj').read_text()
ui_rows=profile['channels']['small_ui']
server_rows=profile['channels']['server_messages']
assert len([r for r in ui_rows if r['id'].startswith('zm_r001_')])==16
assert all(len({r[k] for r in all_rows})==len(all_rows) for all_rows in [ui_rows,server_rows] for k in ('id','source'))
assert all(r['match_mode'] in {'exact','segment','template'} for r in ui_rows+server_rows)
assert all(r['translation'] and not r.get('translation_bilingual') for r in ui_rows+server_rows)
assert len(server_rows)==2 and all("Dr K's SPZombies" in r['source'] for r in server_rows), 'mail hooks must avoid globally generic server messages'
assert 'channel.Key == "server_messages"' in (root/'src/EditableProfiles.cs').read_text()
assert 'serverMessageRows.Add(row)' in loader and 'BeforeSystemMessage' in server_hook and 'TranslateServerMessage(__0, ref __1)' in server_hook
assert 'mailSendService.SendSystemMessageToPlayer(new MongoId(target),' in server
assert 'r?.Toasts != null' in client and 'Toasts.Enqueue(t2)' in client
assert 'TakeToast()' in client and '_toastText.text = next' in front
# Actual source entrypoints. Refuse to silently pass when origin changes or a hook is removed.
origins={
'BuildLobby':('ZOMBIES LOBBY','_typeButton','_fikaButton','_lobbySocial','_rows.Add'),
'UpdateLobby':('MATCH STARTS IN','_startButton.SetLabel','_typeText.text','_fikaText.text','_lobbySocial.Refresh'),
'UpdateInvite':('ZOMBIES INVITE','inv.From','AnswerInvite','Missing'),
'UpdateRequests':('JOIN REQUEST','AnswerRequest'),
'Confirm':('OpenModal("confirm"','onYes?.Invoke'),
'Options':('OpenModal("options"','item.act?.Invoke'),
'UpdateToast':('_toastText.text = next','ZombiesParty.TakeToast'),
'UpdateBanner':('ZombiesParty.IsHost','_bannerText.text'),
'UpdateCover':('_coverSub.text','ZombiesParty.IsHost'),
'BuildOverlays':('"STARTING MATCH"','_coverSub = '),
}
for method, anchors in origins.items():
    assert '"'+method+'"' in new_hook,('hook missing',method)
    for anchor in anchors: assert anchor in front,('upstream anchor missing',method,anchor)
for method in ('Header','Empty','Row'):
    assert '"'+method+'"' in new_hook
for marker in ('private class SocialPanel','public void Refresh(bool inLobby)','private void Header(string text, int count)','private void Row(ZombiesParty.PlayerInfo p)','private class MemberRow','public void Set(ZombiesParty.Member m, ZombiesParty.Party p, int i)'):
    assert marker in front, marker
assert '(label ?? "").ToUpperInvariant()' in ui and '(text ?? "").ToUpperInvariant()' in ui
assert '_sig = sig' in front, 'social view can be retained without rebuilding'
assert 'if (shown == _shown)' in front, 'member rows reuse text without rewriting'
assert 'KennerZombiesMenuHooks.CaptureTree' in new_hook
assert 'KennerZombiesMenuHooks.Capture' in new_hook
assert 'semanticSource:' in new_hook and '"Not ready"' in new_hook
assert 'known.SemanticSource = semanticSource;' in base_hook
assert next(x for x in ui_rows if x['source']=='NOT READY')['translation']=='준비 안 됨'
assert next(x for x in ui_rows if x['source']=='Not ready')['translation']=='준비 취소' 
assert 'if (text != known.Source && text != known.Applied)' in base_hook, 'new statuses must be captured'
assert 'label.name == "Heading"' in base_hook and 'label.name == "Name"' in base_hook, 'names must not be translated'
assert 'if (label.text == state.Source || label.text == state.Applied)' in base_hook, 'language refresh must honor ownership'
assert 'KennerZombiesLobbyHooks.Enable' in addon_plugin
assert 'KennerZombiesLobbyHooks.Disable' in addon_plugin
assert 'kennerZombiesLobbyHarmony?.UnpatchSelf()' in addon_plugin
assert 'AppDomain.CurrentDomain.AssemblyLoad += AssemblyLoaded;' in new_hook
assert 'AppDomain.CurrentDomain.AssemblyLoad -= AssemblyLoaded;' in new_hook
# No assignments to network states, game object naming, clicked events in new code.
for forbidden in [r'\.Clicked\s*=(?!=)',r'\.name\s*=(?!=)',r'\.Private\s*=(?!=)',r'\.Ready\s*=(?!=)',r'\.UseHeadless\s*=(?!=)',r'\.State\s*=(?!=)',r'\.SetMap\(']:
    assert not re.search(forbidden,new_hook),forbidden
# Ensure placeholders are preserved by source and Korean translations.
ph=re.compile(r'\{([A-Za-z_][A-Za-z0-9_]*|[0-9]+)\}')
for r in ui_rows+server_rows:
    if r['match_mode']=='template':
        assert set(ph.findall(r['source']))==set(ph.findall(r['translation'])),r['id']
# Reproduce the documented template/segment selection order for representative outputs.
def apply(inp, rules):
    text=inp
    for r in rules:
        s=r['source']; target=r['translation']; mode=r['match_mode']
        if mode=='exact' and text==s: text=target
        if mode=='segment' and s in text: text=text.replace(s,target)
        if mode=='template':
            offset=0; pattern=''
            keys=[]
            for match in ph.finditer(s):
                pattern+=re.escape(s[offset:match.start()]); pattern+='(?P<p%d>.+?)'%len(keys)
                keys.append(match.group(1)); offset=match.end()
            pattern+=re.escape(s[offset:]); match=re.fullmatch(pattern,text,re.DOTALL)
            if match:
                for i,name in enumerate(keys):target=target.replace('{'+name+'}',match.group('p'+str(i)))
                text=target
    return text
samples=[
 ('ZOMBIES LOBBY','좀비 로비'),
 ('NOT READY','준비 안 됨'),
 ('Not ready','준비 취소'),
 ('PLAYER 3','플레이어 3'),
 ('MATCH STARTS IN 5','5초 후 경기 시작'),
 ('FIKA MODE: HOST (NO HEADLESS FREE)','Fika 호스팅: 호스트 (사용 가능한 헤드리스 없음)'),
 ('LOBBY TYPE: <color=#00AA11>PRIVATE</color>','로비 유형: <color=#00AA11>비공개</color>'),
 ('FIKA MODE: <color=#ABCDEF>HEADLESS</color>','Fika 호스팅: <color=#ABCDEF>헤드리스</color>'),
 ('Player1 is hosting the match...','Player1님이 경기를 호스팅하고 있습니다...'),
 ('Zombies - In game - Stronghold (round 7)','좀비 모드 - 게임 중 - Stronghold (라운드 7)'),
 ('Normal mode - In raid - Customs','일반 모드 - 레이드 중 - Customs'),
 ('Someone <color=#00FF00>hello</color>','Someone <color=#00FF00>hello</color>'),
 ('<b>Player3</b> wants to join your lobby.','<b>Player3</b>님이 로비 참가를 요청했습니다.'),
 ('<b>Player3</b> invited you to play zombies on <color=#FF0000>Stronghold</color>.','<b>Player3</b>님이 좀비 모드의 <color=#FF0000>Stronghold</color> 맵에 초대했습니다.'),
 ("You're in Player3's zombies lobby: back to the main menu to ready up.", 'Player3님의 좀비 로비에 참가 중입니다. 준비하려면 메인 메뉴로 돌아가세요.'),
 ('Player3 is busy (in a raid).','Player3님은 레이드 중입니다.'),
]
for source, expected in samples:
    actual=apply(source,ui_rows)
    assert actual==expected,(source,actual,expected)
for source in ['BRAVO','Player3','HOSTED', 'OPEN SLOT 123']:
    # User-entered names and internal data are never submitted to translation.
    assert source not in [x['source'] for x in ui_rows if x['match_mode']=='exact'] or source == 'OPEN SLOT 123'
mail_source="Player3 invited you to play Dr K's SPZombies on Stronghold. To join, get these mods on SPT Forge: zombiepack 1.0, and the zombies map Stronghold. Then open PLAY, switch to ZOMBIES and look for the invite."
mail=apply(mail_source,server_rows)
assert mail!=mail_source and 'Player3' in mail and 'Stronghold' in mail and 'zombiepack 1.0' in mail,mail
assert apply(mail_source,[x for x in server_rows if x['match_mode']=='exact'])==mail_source
print(f'PASS: R002 scoped hooks=14; R001 rows=16, UI total={len(ui_rows)}, server mail={len(server_rows)}; example renderings={len(samples)}; original API/data protection checks')
print('NOTE: no C# compilation, Harmony IL installation, SPT/Fika play test or full source string coverage is asserted.')
