"""SPZombies R003 static source/registration/render-template contract tests.

No C# compilation or SPT/Fika runtime gameplay is performed by this script.
"""
from pathlib import Path
import argparse
import json
import re

parser=argparse.ArgumentParser()
parser.add_argument('--mod',type=Path,required=True)
args=parser.parse_args()
root=Path(__file__).resolve().parents[2]
mod=args.mod/'src'
read=lambda p:p.read_text(encoding='utf-8-sig')
sources={k:read(mod/(k+'.cs')) for k in ('ZombiesHud','ZombiesRounds','ZombiesPowerUps','ZombiesExfil','ZombiesExfilUi','ZombiesPlugin','ZombiesMatch','ZombiesBarricade','ZombiesPaP','MysteryBox','ZombiesPerks','ZombiesDowned','ZombiesAmmo','ZombiesPower')}
plugin=read(root/'src/Plugin.cs')
hook=read(root/'src/KennerZombiesGameHooks.cs')
profile=json.loads(read(root/'translations/Dr Ks SPZombies.json'))
assert profile['mod_id']=='com.kennerz.zmcore' and profile['mod_version']=='0.1.1'
rows=profile['channels']['small_ui']
r3=[x for x in rows if x['id'].startswith('zm_r003_')]
r12=[x for x in rows if x['id'].startswith(('zm_r001_','zm_r002_'))]
assert len(r12)==140 and len(r3)>=120 and len(rows)>=len(r12)+len(r3)
# Later independent R004+ rounds must not invalidate R003 regression assertions.
assert len({r['source'] for r in rows})==len(rows)
assert len({r['id'] for r in rows})==len(rows)
assert 'KennerZombiesGameHooks.Enable(kennerZombiesGameHarmony, assemblies, data)' in plugin
assert 'KennerZombiesGameHooks.Disable();' in plugin
assert 'kennerZombiesGameHarmony?.UnpatchSelf();' in plugin
assert 'KennerZombiesMenuHooks.Enable' in plugin and 'KennerZombiesLobbyHooks.Enable' in plugin
assert 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad' in hook
assert 'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad' in hook
assert 'PluginVersion' in hook and '"0.1.1"' in hook and 'Kennerz_ZM_Core' in hook
assert 'gameActive?.GetValue(null, null)' in hook, 'exfil panel must be restricted to a zombies match'
assert 'AfterExfilRelabel' in hook and 'Relabel' in sources['ZombiesExfilUi']
assert 'SetLabel' not in hook and 'ZombiesInteraction' not in hook, 'internal action identifiers must not be translated'
assert 'BeforePrompt(ref string __0, ref string __2)' in hook
assert '__1 = T(__1)' in hook and '__3 = T(__3)' in hook
assert '__0 = T(__0)' in hook and '__2 = T(__2)' in hook
assert 'ZombiesHud.To(action)' in sources['ZombiesDowned']
assert 'Prompt("Press", key, To(text), price' in sources['ZombiesHud']
assert 'Prompt(null, null, text, price' in sources['ZombiesHud']
assert 'if (name.StartsWith(Hidden))' in sources['ZombiesHud'], 'hidden interaction should stay hidden'
assert 'return ("", null)' in sources['ZombiesHud']
assert 'LeftText.text = left + (left == 1 ? " ZOMBIE LEFT" : " ZOMBIES LEFT")' in sources['ZombiesRounds']
assert 'private static void DrawLeft(float right, float top, float k, Color shadow)' in sources['ZombiesRounds']
assert sources['ZombiesRounds'].split('private static void DrawLeft',1)[1].split('private static Vector2 CounterSize2',1)[0].count('GUI.Label(')==2
assert 'ReplaceLabels(instructions' in hook and 'nameof(LabelContent)' in hook
assert 'new GUIContent(content)' in hook and 'clone.text = translated;' in hook
assert sources['ZombiesPowerUps'].split('public static void Draw()',1)[1].split('internal class PowerUpDrop',1)[0].count('GUI.Label(')==3
assert 'nameof(LabelString)' in hook and 'expected, string place' in hook
assert 'Log.LogWarning(message)' in sources['ZombiesPlugin']
assert 'NotificationManager.DisplayWarningNotification(message' in sources['ZombiesPlugin']
assert 'NotificationManager.DisplayMessageNotification(message' in sources['ZombiesPlugin']
assert 'TranslateNotifyDisplayOnly' in hook and 'injectAt.Count != 2' in hook
assert '.opcode == OpCodes.Ldarg_0' in hook
assert 'owner.Patch(notify, transpiler:' in hook
assert 'owner.Patch(notify, prefix:' not in hook
assert '"Exfil (round ' in sources['ZombiesExfil']
assert '"Call the exfil (hold the basement)"' in sources['ZombiesExfil']
assert '"EXFIL READY THIS ROUND!"' in sources['ZombiesExfil']
assert '"NOBODY HOLDING!"' in sources['ZombiesExfil']
assert '"EXFIL VOTE"' in sources['ZombiesExfil']
assert '"Basement Exfil"' in sources['ZombiesExfilUi']
assert '"Mystery Box (getting the guns ready...)"' in sources['MysteryBox']
assert '"Pack-a-Punch (already upgraded)"' in sources['ZombiesPaP']
assert '"Quick Revive (none left)"' in sources['ZombiesBarricade']
assert '"MAX AMMO!"' in sources['ZombiesPowerUps']
assert '"WIDOW\'S KISS"' in sources['ZombiesPowerUps']
assert '"to reload"' in sources['ZombiesAmmo']
assert '"Turn on the power"' in sources['ZombiesMatch']
assert '"Revive " + ' in sources['ZombiesDowned']
forbidden=[r'\._location\s*=',r'\.Points\s*=',r'\.Clicked\s*=',r'\.Name\s*=',r'\.Price\s*=',r'\.KeyName\s*=',r'\.AvailableInteractionState\s*=']
for pattern in forbidden: assert not re.search(pattern + r'(?!=)',hook),pattern
# Placeholder invariance and representative template display output (a Python approximation).
ph=re.compile(r'\{([a-zA-Z_]\w*|\d+)\}')
for x in r3:
    assert x['translation'] and not x.get('translation_bilingual')
    if x['match_mode']=='template':
        assert set(ph.findall(x['source']))==set(ph.findall(x['translation'])),x

def translate(english):
    text=english
    for x in rows:
        mode=x.get('match_mode','exact')
        if mode=='exact' and text==x['source']:
            text=x['translation']
        elif mode=='template':
            names=[]; offset=0; pattern=''
            for m in ph.finditer(x['source']):
                pattern+=re.escape(x['source'][offset:m.start()]);
                name=m.group(1)
                if name not in names: names.append(name)
                pattern+='(.+?)';offset=m.end()
            pattern+=re.escape(x['source'][offset:]); match=re.fullmatch(pattern,text,re.S)
            if match:
                rendered=x['translation']
                for name,value in zip(names,match.groups()):rendered=rendered.replace('{'+name+'}',value)
                text=rendered
        elif mode=='segment' and x['source'] in text:
            text=text.replace(x['source'],x['translation'])
    return text
cases={
 'Press':'누르기','Hold':'길게 누르기','to rebuild barrier':'바리케이드 수리',
 'to buy Jugger-Nog':'저거노그 구매','to buy ammo for AK-74':'AK-74 탄약 구매',
 'to pack-a-Punch M4A1':'M4A1 팩어펀치 강화','Pack-a-Punch (needs the power)':'팩어펀치 (전원 필요)',
 'Mystery Box (getting the guns ready...)':'미스터리 박스 (무기 준비 중...)',
 'to revive SoldierA':'SoldierA 소생','to reload':'재장전',
 '1 ZOMBIE LEFT':'남은 좀비 1마리','14 ZOMBIES LEFT':'남은 좀비 14마리',
 'MAX AMMO!':'탄약 최대 보충!','MAX AMMO':'탄약 최대 보충',
 'YOU GOT OUT  -  EXFIL CLOSES IN 0:14':'탈출 성공 - 탈출구 폐쇄까지 0:14',
 'EXFIL OPEN: GET IN  0:34':'탈출구 개방! 진입하세요  0:34',
 'EXFILTRATING 4':'탈출 중 4초',
 'HOLD THE AREA  (3 in)':'방어 구역 유지 (3명 진입)',
 'Leave through the basement?  2/3 yes  (10 s)':'지하실에서 탈출하시겠습니까? 찬성 2/3표 (10초)',
 '[Y] YES        [N] NO':'[Y] 찬성        [N] 반대',
 'Round 15+':'15라운드 이후','Round 20':'20라운드',
 'Hold 55% (empty)':'방어 진행 55% (구역 비어 있음)',
 'EXFIL FAILED: next chance at round 20':'탈출 실패! 다음 기회: 20라운드',
 'The power is on.':'전원이 켜졌습니다.',
 'Basement Exfil':'지하실 탈출구',
}
for en,ko in cases.items():
    result=translate(en)
    assert result==ko,(en,result,ko)
print('OK: KennerZombies R003 static code anchors, data, safety and',len(cases),'representative translations;',len(r3),'new UI rows. Runtime NOT tested.')
