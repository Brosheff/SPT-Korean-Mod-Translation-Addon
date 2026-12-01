"""Hideout Posters R004: RDTranslate.Korean residual UI and server Range Day mail.
This is static/profile integration testing, not an SPT runtime/CLR execution test.
"""
import copy
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
P=ROOT/'translations/Hideout Posters.json'
HOOK=ROOT/'src/HideoutPostersRangeDayHooks.cs'
PLUGIN=ROOT/'src/Plugin.cs'
SERVER=ROOT/'server-src/SPT_Mod_Korean_Server/MessageTranslator.cs'
SERVER_MOD=ROOT/'server-src/SPT_Mod_Korean_Server/Mod.cs'
SERVER_RULES=ROOT/'server-src/SPT_Mod_Korean_Server/ServerTextRules.cs'
ORIGINAL_CLIENT=ROOT/'docs/reference-data/HideoutPosters-0.5.22/R003/HideoutPostersClient.cs'
ORIGINAL_SERVER=ROOT/'docs/reference-data/HideoutPosters-0.5.22/R004/Mod.cs'
KO=ROOT/'docs/reference-data/HideoutPosters-0.5.22/R004/rd_ko.txt'
STORED_R003='b91685e716fb3b612a5b8fc0f8974762a885ad50a2e9be7805f26769ea3fc568'
ENGLISH = [
 "20 seconds. The screen calls the target to hit: LEFT, MIDDLE or RIGHT, and it changes every 1.5 s. +10 on the right one, −10 on the wrong one, −5 for a miss.",
 "The 3 standing targets of the range can't be found",
]
FRENCH = [
 "20 secondes. L'écran annonce la cible à abattre : GAUCHE, MILU ou DROITE, et elle change toutes les 1,5 s. +10 sur la bonne, −10 sur la mauvaise, −5 à côté.".replace('MILU','MILIEU'),
 'Les 3 cibles sur pied du stand sont introuvables',
]
TIERS={'COMMON':'일반','UNCOMMON':'고급','RARE':'희귀','EPIC':'에픽','LEGENDARY':'전설'}
TAUNTS={
 'you got what you deserve.':'딱 네 수준에 맞는 보상이야.',
 'even a blind Scav does better.':'눈먼 스캐브도 너보다는 잘 쏘겠다.',
 'the range filed a complaint.':'사격장에서 항의가 들어왔어.',
 "here's your prize, champ.":'상이다, 챔피언.',
 'the targets are still laughing at you.':'표적들이 아직도 널 비웃고 있어.',
 "keep this, it's more useful than your gun.":'이거나 챙겨. 네 총보다 쓸모 있을 거야.',
 'Ragman himself laughed.':'래그맨도 웃더라.',
 'did your bullets go on vacation?':'네 탄환은 휴가라도 갔냐?',
 'this consolation prize is already too generous.':'이 위로상도 너한텐 과분해.',
}

def canonical(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def errors(profile,hook,plugin,client,mod,ko,server_code,server_mod,server_rules):
    fail=[]
    def check(ok,msg):
        if not ok:fail.append(msg)
    check((profile.get('mod_id'),profile.get('mod_version'))==('praedlab.hideoutposters','0.5.22'),'identity/version')
    channels=profile.get('channels',{})
    ui=channels.get('small_ui',[]); mail=channels.get('server_messages',[])
    check(len(ui)>=220,'R003+R004 UI prefix present')
    previous=json.loads((ROOT/"docs/records/work-history/HideoutPosters-0.5.22/R005/R005-previous-r003-rules.json").read_text(encoding='utf8'))
    check(canonical(previous)==STORED_R003,'R003 original 216-row audit baseline')
    check(all(ui[i]==previous[i] for i in range(216) if i != 140),'R003 preserved apart from R005 narrow correction')
    check(ui[140]=={'id':'hideout.posters.ui.141','source':r' / (?<total>[0-9]+) unlocked','translation':' / {total}개 해금','match_mode':'regex_segment'},'R005 R003 scoped correction')
    check(len(mail)>=19,'R004 mail rows preserved')
    check(len({r.get('id') for r in ui})==len(ui),'UI IDs unique')
    check(len({r.get('source') for r in ui})==len(ui),'UI sources unique')
    check(len({r.get('id') for r in mail})==len(mail),'mail IDs unique')
    check(len({r.get('source') for r in mail})==len(mail),'mail source unique')
    mapping=dict(l.split('=',1) for l in ko.splitlines() if '=' in l)
    check(sum('=' in line for line in ko.splitlines())==254,'KO own table has 254 mapping rows')
    for a,b in zip(FRENCH,ENGLISH):check(mapping.get(a)==b,'native ko residue '+a[:30])
    expected_ui_sources=ENGLISH+FRENCH
    for source in expected_ui_sources:
        rows=[r for r in ui[216:220] if r.get('source')==source]
        check(len(rows)==1 and rows[0].get('match_mode')=='segment' and re.search('[가-힣]',rows[0].get('translation','')),'UI guarded source: '+source[:38])
    check(len(ui[216:220])==4,'only 4 residual UI rows')
    check('class RDTranslate : MonoBehaviour' in client and 'internal static string Tr(string s)' in client and 'var tr = Tr(cur)' in client,'native RDTranslate display path')
    check('rd_" + loaded + ".txt"' in client and 'GetManifestResourceStream' in client and 'GetComponentsInChildren<TMP_Text>(true)' in client,'own language table route')
    for s in ('HideoutPostersRangeDayHooks.Enable', 'HideoutPostersRangeDayHooks.Disable', 'hideoutPostersRangeDayHarmony?.UnpatchSelf()'):
        check(s in plugin,'Plugin lifecycle '+s)
    for s in ('OwnerType = "PraEDLab.HideoutPosters.RDTranslate"', 'PluginType = "PraEDLab.HideoutPosters.PostersPlugin"', '"0.5.22"', 'GetMethod("Tr"', 'GetProperty("Code"', 'Code', '"ko"', 'profiles.Translate(Profile, Channel, __result)', 'LocaleMode.IsKoreanMode()', 'AssemblyLoad += OnAssemblyLoad', 'AssemblyLoad -= OnAssemblyLoad', 'AfterTr(MethodBase __originalMethod, ref string __result)'):
        check(s in hook,'narrow Korean UI hook '+s)
    check('GameObject' not in hook and 'GetComponentsInChildren' not in hook and 'UnityEngine' not in hook and 'SendReward' not in hook,'hook does not rewrite gameplay/GUI')
    check('SendSystemMessageToPlayer(session, msg, items)' in mod,'system mail sender')
    check('new RouteAction<RewardRequest>("/hideoutposters/reward"' in mod,'exact source route')
    check('CultureRegistry.Get(sessionId)' in server_mod and 'TranslateServerMessage(__0, ref __1)' in server_mod,'session culture + system mail prefix')
    check('document.channels.TryGetValue("server_messages"' in server_code and 'serverMessageRows.Add(row)' in server_code and 'return serverMessageRules.Translate(source, culture)' in server_code,'mail profile load')
    check('"template"' in server_rules and '"segment"' in server_rules,'server mode support')
    bysrc={r['source']:r for r in mail if r.get('source')}
    for tier,korean in TIERS.items():
        check('"'+tier+'"' in mod,'tier original '+tier)
        prefix='Range Day: reward '+tier
        for label in (False,True):
            source=prefix+(' ({label})' if label else '')
            row=bysrc.get(source,{})
            check(row.get('translation')=='Range Day: '+korean+' 보상'+(' ({label})' if label else '') and row.get('match_mode')==('template' if label else 'exact'),'tier row '+source)
    for english,korean in TAUNTS.items():
        check('"'+english+'"' in mod,'taunt original '+english)
        source='Range Day · {label}: '+english
        row=bysrc.get(source,{})
        check(row.get('translation')=='Range Day · {label}: '+korean and row.get('match_mode')=='template','taunt row '+english)
    check(all(not r.get('trader_id') and r.get('match_mode') in ('exact','template') for r in mail),'mail scope/mode')
    check(all('{label}' in r['translation'] if '{label}' in r['source'] else True for r in mail),'template field preserved')
    return fail

def render_mail(rows, source):
    # Independent test-side model of exact/anchored template matching, not the CLR runtime.
    text=source
    for row in rows:
        if row['match_mode']=='exact':
            if text==row['source']:text=row['translation']
            continue
        pattern=re.escape(row['source']).replace(re.escape('{label}'),r'(?P<label>.+?)')
        m=re.fullmatch(pattern,text,re.DOTALL)
        if m:text=row['translation'].replace('{label}',m.group('label'))
    return text

def main():
    d=json.loads(P.read_text(encoding='utf-8'))
    hook=HOOK.read_text(encoding='utf-8')
    plug=PLUGIN.read_text(encoding='utf-8')
    cl=ORIGINAL_CLIENT.read_text(encoding='utf-8-sig')
    mod=ORIGINAL_SERVER.read_text(encoding='utf-8-sig')
    ko=KO.read_text(encoding='utf-8-sig')
    sc=SERVER.read_text(encoding='utf-8');sm=SERVER_MOD.read_text(encoding='utf-8');sr=SERVER_RULES.read_text(encoding='utf-8')
    args=(hook,plug,cl,mod,ko,sc,sm,sr)
    assert not errors(d,*args),errors(d,*args)
    rows=d['channels']['server_messages']
    for tier,korean in TIERS.items():
        label='Groupement · 테스트 2회'
        for orig,want in (
          ('Range Day: reward '+tier,'Range Day: '+korean+' 보상'),
          ('Range Day: reward '+tier+' ('+label+')','Range Day: '+korean+' 보상 ('+label+')')
        ):assert render_mail(rows,orig)==want,(orig,render_mail(rows,orig),want)
    for taunt,translated in TAUNTS.items():
        orig='Range Day · 그룹 2: '+taunt
        assert render_mail(rows,orig)=='Range Day · 그룹 2: '+translated,orig
    for orig in ('Range Day: reward INVALID (test)','Unrelated system reward COMMON (test)','Range Day · group: unknown taunt','Range Day: reward COMMON ()'):
        assert render_mail(rows,orig)==orig,orig
    mutations=[]
    def mutate_profile(name,fn):
        x=copy.deepcopy(d);fn(x);assert errors(x,*args),name;mutations.append(name)
    mutate_profile('drop Korean residue',lambda d:d['channels']['small_ui'].pop(219))
    mutate_profile('corrupt residual English',lambda d:d['channels']['small_ui'][216].update(source='20 second'))
    mutate_profile('wrong residual mode',lambda d:d['channels']['small_ui'][217].update(match_mode='exact'))
    mutate_profile('overwrite R003 UI',lambda d:d['channels']['small_ui'][0].update(translation='SOMETHING'))
    mutate_profile('drop one mail',lambda d:d['channels']['server_messages'].pop(18))
    mutate_profile('duplicate mail ID',lambda d:d['channels']['server_messages'][1].update(id=d['channels']['server_messages'][0]['id']))
    mutate_profile('corrupt reward tier name',lambda d:d['channels']['server_messages'][0].update(source='Range Day: reward FAKE'))
    mutate_profile('corrupt mail translation',lambda d:d['channels']['server_messages'][0].update(translation='ERROR'))
    mutate_profile('change mail placeholder',lambda d:d['channels']['server_messages'][0].update(translation='Range Day 보상 {missing}'))
    mutate_profile('wrong mod',lambda d:d.update(mod_id='fake'))
    def mutate_code(name,h):
        assert errors(d,h,plug,cl,mod,ko,sc,sm,sr),name;mutations.append(name)
    mutate_code('disable source version guard',hook.replace('GetProperty("Code"','GetProperty("Language"'))
    mutate_code('disable Korean language guard',hook.replace('LocaleMode.IsKoreanMode()','LocaleMode.IsEnglishMode()'))
    mutate_code('remove exact RDTranslate target',hook.replace('GetMethod("Tr"','GetMethod("TranslateAny"'))
    assert len(mutations)==13
    print('OK: R004 source 254 own-locale pairs, 2 residual English messages / 4 bounded UI rules; server 19 mail rules; 5 reward tiers, 9 taunts; 13 injected failures rejected')
    print('OK: R003 UI preserved except one documented narrow R005 collision fix; callback and system mail source wiring statically present; non-Range Day messages unchanged in model')
    print('LIMIT: no actual C# compile / Harmony / SPT game, Range Day resource embedding and 3rd-party mail behavior remain unverified')

if __name__=='__main__':main()
