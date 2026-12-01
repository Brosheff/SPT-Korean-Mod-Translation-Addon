"""R005 source-to-output regression. Only static simulation; not a Unity/Harmony run."""
import copy
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/'translations/Hideout Posters.json'
PLUGIN=ROOT/'src/Plugin.cs'
HOOK=ROOT/'src/HideoutPostersAuxDisplayHooks.cs'
SRC=ROOT/'docs/reference-data/HideoutPosters-0.5.22/R003/HideoutPostersClient.cs'
MOD=ROOT/'docs/reference-data/HideoutPosters-0.5.22/R004/Mod.cs'
NATIVE=ROOT/'docs/reference-data/HideoutPosters-0.5.22/R004/rd_ko.txt'
GRADES={'ABSURDE':'황당','COMMUN':'일반','PEU COMMUN':'고급','RARE':'희귀','ÉPIQUE':'에픽','LÉGENDAIRE':'전설'}

def translate(rows,text):
    for r in rows:
        source,translated,mode=r['source'],r['translation'],r['match_mode']
        if mode=='exact' and text==source:text=translated
        elif mode=='segment' and source in text:text=text.replace(source,translated)
        elif mode=='regex_segment':
            pattern=source.replace('(?<total>', '(?P<total>')
            m=re.search(pattern,text,re.DOTALL)
            if m:
                rendered=translated
                for k,v in m.groupdict().items():rendered=rendered.replace('{'+k+'}',v)
                text=text[:m.start()]+rendered+text[m.end():]
        elif mode=='template':
            name_list=re.findall(r'\{(\w+)\}',source)
            parts=re.split(r'\{\w+\}',source)
            pattern='\\A'+''.join(re.escape(a)+ ('(?P<'+name_list[i]+'>.+?)' if i<len(name_list) else '') for i,a in enumerate(parts))+'\\Z'
            m=re.fullmatch(pattern,text,re.DOTALL)
            if m:
                text=translated
                for k,v in m.groupdict().items():text=text.replace('{'+k+'}',v)
    return text

def errors(d,hook,plugin,source,server,native):
    out=[]
    def ck(valid,msg):
        if not valid:out.append(msg)
    channels=d.get('channels',{});ui=channels.get('small_ui',[]);mail=channels.get('server_messages',[])
    ck((d.get('mod_id'),d.get('mod_version'))==('praedlab.hideoutposters','0.5.22'),'profile identity')
    ck(len(ui)==238 and len(mail)==28,'R005 channel counts')
    ck(len({x['id'] for x in ui})==len(ui) and len({x['source'] for x in ui})==len(ui),'unique UI rules')
    ck(len({x['id'] for x in mail})==len(mail) and len({x['source'] for x in mail})==len(mail),'unique mail rules')
    for frag in ['void Collect(Camera cam)','FreePlace.Toast','tear down « ','already in your collection','UNLOCKED: « ','torn down (already unlocked)','void UpdateHud()']:
        ck(frag in source, 'raid toast original: '+frag)
    samples=[('[Y] tear down « Custom name »','[Y] « Custom name » 뜯어내기'),
             ('« 한글_file 7 » already in your collection','« 한글_file 7 » 이미 수집한 포스터입니다'),
             ('UNLOCKED: « Space-A »  (8 / 16)','획득: « Space-A »  (8 / 16)'),
             ('« Space-A » torn down (already unlocked)','« Space-A » 철거 완료(이미 수집함)')]
    for raw,want in samples:ck(translate(ui,raw)==want, 'raid dynamic preserved: '+raw)
    ck(translate(ui, '   ·   collection: 8 / 16 unlocked')=='   ·   수집: 8 / 16개 해금','R003 original collection counter preserved')
    ck(translate(ui,'collectable PEN Studio item')=='collectable PEN Studio item','filename with PEN left untouched')
    ck(translate(ui,'« Unknown Poster » remains in the game')=='« Unknown Poster » remains in the game','user name not modified by unrelated input')
    for frag in ['class MysteryCards : MonoBehaviour','static readonly string[] TN','texts[i].text = TN[tier[i]]','GameObject("HideoutPosters_MysteryCards")','void Update()']:
        ck(frag in source,'world source: '+frag)
    native_map=dict(s.split('=',1) for s in native.splitlines() if '=' in s)
    for g,ko in GRADES.items():
        ck(native_map.get(g)==ko,'native grade match '+g)
        for tail,kotail in [('TA CARTE','내 카드'),('raté','빗나감')]:
            raw=g+'\n<size=60%>'+tail+'</size>'
            want=ko+'\n<size=60%>'+kotail+'</size>'
            ck(translate(ui,raw)==want,'3D world result '+raw)
    for frag in ['internal static RenderTexture Render(RenderTexture rt)','tx.text = "<b>" + LastName', '">PEN "','   DMG "','bcam.Render()']:
        ck(frag in source,'AmmoCard source '+frag)
    raw='<b>USER 7.62x39</b>   <color=#8A8A85>|</color>   27 m\n<color=#7BD35A>PEN 40</color>   <color=#8A8A85>|</color>   DMG 83'
    expected=raw.replace('PEN ','관통 ').replace('DMG ','피해 ')
    ck(translate(ui,raw)==expected,'AmmoCard name/numbers preserved')
    ck('static readonly string[] TauntsEn' in server and 'req.label ?? ""' in server and 'SendSystemMessageToPlayer(session, msg, items)' in server,'server nullable label')
    for row in mail[:19]:
        if '.taunt.' in row['id']:
            raw=row['source'].replace('{label}','')
            want=row['translation'].replace('{label}','')
            ck(translate(mail,raw)==want,'empty label mail fallback '+raw)
    ck(translate(mail,'Range Day · : unrelated message')=='Range Day · : unrelated message','unrelated mail untouched')
    ck('GetType("PraEDLab.HideoutPosters.MysteryCards"' in hook and 'GetType("PraEDLab.HideoutPosters.AmmoCard"' in hook,'target types')
    ck('GetRawConstantValue(), "0.5.22"' in hook and 'GetMethod("Render"' in hook,'version and method guard')
    ck('GetField("texts"' in hook and 'GetField("shown"' in hook and 'shown[i]' in hook,'world only shown output')
    ck('"set_text"' in hook and 'count != 1' in hook and 'SetAmmoText' in hook,'one setter only before Render')
    ck('LocaleMode.IsKoreanMode()' in hook,'Korean-mode gate')
    ck('sourceLanguageKorean' in hook and 'string.Equals(code.GetValue(null) as string, "ko"' in hook,'language selection')
    ck('HasHangul(translated)' in hook and 'EnsureFont(label, state, translated)' in hook and 'state.Source' in hook,'font and language restoration')
    ck('HideoutPostersAuxDisplayHooks.Enable' in plugin and 'HideoutPostersAuxDisplayHooks.Disable' in plugin and 'hideoutPostersAuxHarmony?.UnpatchSelf()' in plugin,'hook lifecycle')
    ck('SaveFile' not in hook and 'UnlockedCount' not in hook and 'Random' not in hook and 'items.Add(' not in hook,'game state untouched')
    return out

def main():
    d=json.loads(P.read_text(encoding='utf8'))
    hook=HOOK.read_text(encoding='utf8');plugin=PLUGIN.read_text(encoding='utf8')
    source=SRC.read_text(encoding='utf-8-sig');server=MOD.read_text(encoding='utf-8-sig');native=NATIVE.read_text(encoding='utf-8-sig')
    args=(hook,plugin,source,server,native)
    assert not errors(d,*args),errors(d,*args)
    mutations=[]
    for label,edit in [
        ('drop world card',lambda x:x['channels']['small_ui'].pop(226)),
        ('drop ammo segment',lambda x:x['channels']['small_ui'].pop()),
        ('drop raid UI template',lambda x:x['channels']['small_ui'].pop(221)),
        ('change source ID',lambda x:x.update(mod_id='invalid')),
        ('wrong own card',lambda x:x['channels']['small_ui'][224].update(translation='BAD')),
        ('duplicate rule',lambda x:x['channels']['small_ui'][221].update(id=x['channels']['small_ui'][220]['id'])),
        ('remove mail fallback',lambda x:x['channels']['server_messages'].pop()),
        ('wrong mail taunt',lambda x:x['channels']['server_messages'][19].update(source='Range Day · : wrong')),
        ('damaged guard',lambda x:x['channels']['small_ui'][220].update(match_mode='exact')),
    ]:
        x=copy.deepcopy(d);edit(x);assert errors(x,*args),label;mutations.append(label)
    for label,newhook in [
        ('remove version',hook.replace('GetRawConstantValue(), "0.5.22"','GetRawConstantValue(), "0.5.21"')),
        ('wrong method',hook.replace('GetMethod("Render"','GetMethod("UpdateAll"')),
        ('remove label setter constraint',hook.replace('count != 1','count > 100')),
        ('remove culture gate',hook.replace('LocaleMode.IsKoreanMode()','LocaleMode.IsEnglishMode()')),
    ]:
        assert errors(d,newhook,plugin,source,server,native),label;mutations.append(label)
    assert len(mutations)==13
    print('PASS R005: 4 dynamic raid prompts; 12 independent world-card outputs; 2 TV caption segments; 9 blank-label mail variants; 13 injected faults caught')
    print('PASS R005: owner/version/symbol guards and lifecycle statically connected; user image filenames, keyboard keys, scores, item names preserved in test inputs')
    print('LIMIT: simulated text matching and code signature scan only; NOT a CLR execution, IL transpiler, Harmony or SPT game test')
if __name__=='__main__':main()
