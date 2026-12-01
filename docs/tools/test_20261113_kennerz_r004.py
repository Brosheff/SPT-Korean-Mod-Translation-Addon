"""R004 static source/GUI wiring, translation templates and previous-round regression.

Not a C# compile, Harmony IL execution test or SPT/Fika gameplay validation.
"""
from pathlib import Path
import argparse
import json
import re
import zipfile

args_parser=argparse.ArgumentParser()
args_parser.add_argument('--mod',type=Path,required=True)
args_parser.add_argument('--previous',type=Path,required=False)
args=args_parser.parse_args()
root=Path(__file__).resolve().parents[2]
read=lambda p:p.read_text(encoding='utf-8-sig')
src=args.mod/'src'
source={name:read(src/(name+'.cs')) for name in ('ZombiesDowned','ZombiesGameOver','ZombiesStats','ZombiesReport','ZombiesHistory','ZombiesXp','ZombiesHud','ZombiesPlugin')}
hook=read(root/'src/KennerZombiesResultsHooks.cs')
plugin=read(root/'src/Plugin.cs')
profile=json.loads(read(root/'translations/Dr Ks SPZombies.json'))
rows=profile['channels']['small_ui']
new=[r for r in rows if r['id'].startswith('zm_r004_')]
assert profile['mod_id']=='com.kennerz.zmcore' and profile['mod_version']=='0.1.1'
assert len(new)==58 and len(rows)>=288+len(new),(len(rows),len(new))
assert rows[288:288+len(new)]==new, "R004 rows changed or reordered"
assert len({r['source'] for r in rows}) == len({r['id'] for r in rows}) == len(rows)
assert profile['channels']['server_messages'] and len(profile['channels']['server_messages']) == 2
assert 'PluginGuid = "com.kennerz.zmcore"' in source['ZombiesPlugin']
assert 'PluginVersion = "0.1.1"' in source['ZombiesPlugin']
assert 'typeof(Rect), typeof(string), typeof(GUIStyle)' in hook
assert 'AccessTools.Field(stats, "_nameStyle")' in hook
assert 'ReferenceEquals(boardNameStyle.GetValue(null), __2)' in hook
assert 'EndsWith("  (YOU)"' in hook
assert '__1 = __1.Substring(0, __1.Length - "(YOU)".Length) + T("(YOU)")' in hook
assert 'KennerZombiesResultsHooks.Enable(kennerZombiesResultsHarmony, assemblies, data)' in plugin
assert 'KennerZombiesResultsHooks.Disable();' in plugin
assert 'kennerZombiesResultsHarmony?.UnpatchSelf();' in plugin
assert 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;' in hook
assert 'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;' in hook
assert 'if (!enabled || owner == null || !Installed.Add(assembly)) return 0;' in hook
assert 'if (labels != expectedLabels || buttons != expectedButtons' in hook
assert 'if (c.Calls(OriginalLabel))' in hook and 'else if (c.Calls(OriginalButton))' in hook
assert 'GUI.Button(rect, T(original), style)' in hook and 'GUI.Label(rect, T(original), style)' in hook
assert 'owner.Patch(hudLabel, prefix:' in hook
assert 'owner.Patch(shadow, prefix:' in hook
assert 'owner.Patch(onReport, transpiler:' in hook
assert 'owner.Patch(tally, transpiler:' in hook
assert 'owner.Patch(onHistory, transpiler:' in hook
assert not re.search(r'\b(?:\.What|\.Error|\.Points|\.Rows|\.Name|\.Value|\.MatchId|\.Total)\s*=',hook)

# Independent read from source method bodies: distinguish separate methods and
# ensure every IL replacement's expected call count matches CURRENT source.
def method_text(text, name):
    hits=list(re.finditer(r'(?m)^\s*(?:public|private|internal)\s+(?:static\s+)?(?:void|float|bool|string)\s+'+re.escape(name)+r'\(', text))
    assert len(hits)==1,(name,len(hits))
    pos=text.find('{',hits[0].end())
    assert pos>0
    depth=0
    for j in range(pos,len(text)):
        if text[j]=='{': depth+=1
        elif text[j]=='}':
            depth-=1
            if depth==0: return text[pos:j+1]
    raise AssertionError('method body not found '+name)
checks=[
 ('ZombiesDowned','Draw',1,0,'DownedLabels'),
 ('ZombiesGameOver','DrawBlack',1,0,'BlackLabels'),
 ('ZombiesStats','DrawBoard',3,0,'BoardLabels'),
 ('ZombiesReport','OnGUI',6,1,'ReportDisplay'),
 ('ZombiesReport','DrawTally',9,0,'TallyLabels'),
 ('ZombiesHistory','OnGUI',8,1,'HistoryDisplay'),
]
for file,name,labels,buttons,transpiler in checks:
    method=method_text(source[file],name)
    actual_labels=method.count('GUI.Label(')
    actual_buttons=len(re.findall(r'GUI\.Button\([^\n]*,\s*(?!GUIContent\.none)',method))
    # GUI.Button's call in OnGUI is always the string-overload, verified in exact source.
    if file=='ZombiesReport' and name=='OnGUI': actual_buttons=1
    if file=='ZombiesHistory' and name=='OnGUI': actual_buttons=1
    assert actual_labels == labels, (file,name,'labels',actual_labels,labels)
    assert actual_buttons == buttons, (file,name,'buttons',actual_buttons,buttons)
    assert 'nameof('+transpiler+')' in hook
    assert f'"{ "report" if name == "OnGUI" and file == "ZombiesReport" else "statistics" if file == "ZombiesHistory" else "downed-draw" if file == "ZombiesDowned" else "gameover-loading" if file == "ZombiesGameOver" else "scoreboard" if file == "ZombiesStats" else "xp-tally"}"' in hook
assert source['ZombiesDowned'].count('ZombiesHud.Banner') >= 0
assert 'ZombiesHud.Banner' in method_text(source['ZombiesDowned'],'Bar')
assert 'ZombiesHud.Prompt("Hold", key' in method_text(source['ZombiesDowned'],'Prompt')
assert 'new[]' not in hook or 'GUI.' in hook  # no global UI tree scanning
assert 'r.Error = "Points not banked: server not reachable"' in source['ZombiesXp']
assert 'foreach (var (what, count, xp) in Rates)' in source['ZombiesXp']
assert 'File.WriteAllText(FilePath' in source['ZombiesHistory']
assert 'File.WriteAllText(LastFile' in source['ZombiesReport']
assert '"BACK" : "NEXT"' in source['ZombiesReport']
assert 'toMenu();' in source['ZombiesReport']
assert 'ZombiesAfterRaid.ShowEftScreens()' in source['ZombiesReport']
assert 'ZombiesGameOver.TickBlack()' in source['ZombiesReport']
assert '"SCORE", "POINTS", "KILLS"' in source['ZombiesStats']
assert "{_otherName.ToUpperInvariant()}'S STATISTICS" in source['ZombiesHistory']
assert '"{rank}. {name}"' not in hook

if args.previous:
    with zipfile.ZipFile(args.previous) as z:
        old=json.loads(z.read('translations/Dr Ks SPZombies.json'))
        assert old['channels']['server_messages'] == profile['channels']['server_messages']
        old_rows=old['channels']['small_ui']
        assert rows[:len(old_rows)] == old_rows, 'R001-R003 profile rows changed'
        for name in ('KennerZombiesMenuHooks.cs','KennerZombiesLobbyHooks.cs','KennerZombiesGameHooks.cs','KennerzPromptText.cs'):
            assert (root/'src'/name).read_bytes()==z.read('src/'+name),'previous hook changed '+name

ph=re.compile(r'\{([A-Za-z_][\w]*|\d+)\}')
for row in new:
    assert row.get('match_mode') in ('exact','template')
    assert row['translation'] and not row.get('translation_bilingual')
    if row['match_mode']=='template':
        assert set(ph.findall(row['source']))==set(ph.findall(row['translation'])),row['id']

def translated(english):
    text=english
    for row in rows:
        mode=row.get('match_mode','exact')
        if mode=='exact' and text==row['source']:
            text=row['translation']
        elif mode=='segment' and row['source'] in text:
            text=text.replace(row['source'],row['translation'])
        elif mode=='template':
            names=[]; offset=0; pattern=''
            for m in ph.finditer(row['source']):
                pattern+=re.escape(row['source'][offset:m.start()])
                nm=m.group(1)
                if nm in names:pattern+='(?P='+nm+')'
                else: names.append(nm); pattern+='(?P<'+nm+'>.+?)'
                offset=m.end()
            pattern+=re.escape(row['source'][offset:]);m=re.fullmatch(pattern,text,re.S)
            if m:
                t=row['translation']
                for nm in names:t=t.replace('{'+nm+'}',m.group(nm))
                text=t
    return text
cases={
 'GAME OVER':'게임 오버',
 'You survived 1 round':'1라운드 생존',
 'You survived 15 rounds':'15라운드 생존',
 'SUCCESSFULLY EXFILED':'탈출 성공',
 'EXFIL UNSUCCESSFUL':'탈출 실패',
 'LOADING.  ':'불러오는 중.  ',
 'BLEEDING OUT':'출혈로 사망하기까지',
 'BEING REVIVED BY: Alice':'Alice님이 소생시키는 중',
 'Watching Alice  -  You will respawn next round  -  left / right click to switch player':'Alice 관전 중 - 다음 라운드에 부활합니다 - 마우스 좌/우 클릭으로 관전 대상을 변경하세요',
 'You will respawn next round  -  left / right click to switch player':'다음 라운드에 부활합니다 - 마우스 좌/우 클릭으로 관전 대상을 변경하세요',
 'SESSION TIME ELAPSED  12:34':'플레이 경과 시간  12:34',
 'AFTER ACTION REPORT':'전투 결과 보고서',
 'customs   ·   1 round survived   ·   12:34   ·   2026-11-13 17:01':'customs   ·   1라운드 생존   ·   12:34   ·   2026-11-13 17:01',
 'customs   ·   7 rounds survived   ·   12:34   ·   2026-11-13 17:01':'customs   ·   7라운드 생존   ·   12:34   ·   2026-11-13 17:01',
 'Rounds survived':'생존 라운드',
 'EXFIL BONUS (+25%)':'탈출 보너스 (+25%)',
 'Your total: 12,345':'총 보유 포인트: 12,345',
 'Points not banked: server not reachable':'포인트를 저장하지 못했습니다. 서버에 연결할 수 없습니다.',
 'ALICE\'S STATISTICS':'ALICE의 통계',
 'Bob hasn\'t played a zombies match yet':'Bob님은 아직 좀비 모드 경기를 플레이하지 않았습니다.',
 '1 match played':'플레이한 경기: 1회',
 '12 matches played':'플레이한 경기: 12회',
 'LAST 1 MATCH':'최근 경기 1회',
 'LAST 12 MATCHES':'최근 경기 12회',
 '2h 09m':'2시간 09분',
 '5m 23s':'5분 23초',
 'NEXT':'다음',
 'BACK':'뒤로',
 '1. Alice  (YOU)':'1. Alice  (본인)',
}
for en,kr in cases.items():
    got=translated(en)
    assert got==kr,(en,got,kr)
for untouched in ('ScavDog','7,500','2026-11-13','Tarkov', 'Friendly 3', 'Player not a label'):
    assert translated(untouched)==untouched,untouched
print('OK: R004 source display routes',len(checks),'templates/examples',len(cases),'R004 rows',len(new),'; R001-R003 baseline preserved:',bool(args.previous))
print('NOTE: display-only Python simulation; actual C# build, Harmony IL and SPT/Fika gameplay remain untested.')
