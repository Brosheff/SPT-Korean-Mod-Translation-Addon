#!/usr/bin/env python3
"""Static R004 source-to-profile-to-hook and mail routing regression.

Does not compile C#, execute Harmony, or verify actual in-game UI/mail.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def require(ok, reason):
    if not ok: raise AssertionError(reason)

def simulate_template(row, source):
    names=[]
    parts=re.split(r'(\{[A-Za-z_][A-Za-z_0-9]*\})',row['source'])
    regex=''
    for part in parts:
        if part.startswith('{') and part.endswith('}'):
            n=part[1:-1]; names.append(n);regex+=f'(?P<{n}>.+?)'
        else: regex+=re.escape(part)
    m=re.fullmatch(regex,source,re.S)
    if not m: return None
    translated=row['translation']
    for key,value in m.groupdict().items(): translated=translated.replace('{'+key+'}',value)
    return translated

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--original',required=True,type=Path)
    a.add_argument('--prior',required=True,type=Path)
    args=a.parse_args()
    profile=json.loads((ROOT/'translations/Hideout Last Stand.json').read_text('utf-8'))
    require(profile['mod_id']=='jrs.hideoutsiege' and profile['mod_version'] in {'0.1.0','0.1.3'},'identity/version')
    original_client=(args.original/'client/SiegeDefeatScreen.cs').read_text('utf-8')
    original_server=(args.original/'server/SiegeDefeat.cs').read_text('utf-8')
    rack=(args.original/'server/SiegeRackGear.cs').read_text('utf-8')
    with zipfile.ZipFile(args.prior) as z:
        earlier=json.loads(z.read('translations/Hideout Last Stand.json'))
        require(profile['channels']['small_ui'][:len(earlier['channels']['small_ui'])]==earlier['channels']['small_ui'], 'R001-R003 UI rules changed')
        require(profile['channels']['locale']==earlier['channels']['locale'], 'R001 locale changed')
        require(profile['channels']['decor_names']==earlier['channels']['decor_names'], 'R003 decor changed')
        current_f12=json.loads((ROOT/'config-ui/jrs.hideoutsiege.json').read_text())
        prior_f12=json.loads(z.read('config-ui/jrs.hideoutsiege.json'))
        require([e for e in current_f12['entries'] if e['key'] != 'Announcements'] == prior_f12['entries'], 'original F12 entries changed')
    r004_start=len(earlier['channels']['small_ui'])
    # Later rounds append rules; lock the original 32 R004 rules, not the whole tail.
    ui=profile['channels']['small_ui'][r004_start:r004_start+32]
    npc=profile['channels']['npc_messages']; system=profile['channels']['server_messages']
    require(len(ui)==32 and len(npc)==8 and len(system)==1,'R004 scoped rule counts')
    require(all(x['id'].startswith('hls_r004_') for x in ui+npc+system),'R004 row ID')
    require(len({x['source'] for x in ui})==len(ui),'UI duplicate source')
    require(all(x['trader_id']=='54cb50c76803fa8b248b4571' for x in npc),'Prapor source ID changed')
    require(all('trader_id' not in x for x in system),'SYSTEM wrongly scoped to trader')
    # Each static display source must literally exist in the original screen or its wrecked data source.
    composed={'level {before} → level {after}','{level} of 3','Reinforced → Plain','Barred → Reinforced'}
    for r in ui:
        require(r['source'] in original_client+original_server or r['source'] in composed,'UI source unverified: '+r['source'])
        if r['match_mode']=='template':
            left=set(re.findall(r'\{(\w+)\}',r['source']))
            right=set(re.findall(r'\{(\w+)\}',r['translation']))
            require(left==right,'UI placeholder mismatch')
    for s in ('NEXT','BACK','HIDEOUT OVERRUN','WHAT THEY TOOK','Health left','Your defences'):
        require(s in original_client,'defeat display original missing '+s)
    for s in ('SendDirectNpcMessageToPlayer(session, "54cb50c76803fa8b248b4571"','MessageType.MessageWithItems','string what =','string broke ='):
        require(s in original_server, 'NPC mail source changed: '+s)
    for s in ('SendSystemMessageToPlayer(session,','Your stash was full, so here\'s what you put away'):
        require(s in rack, 'SYSTEM source changed: '+s)
    require(system[0]['source'] in rack,'SYSTEM exact source not found')
    src_mail='They overran your hideout. While you were down they went through your stash and took '
    mail_end=' You came round badly hurt: patch yourself up before your next raid.'
    msg0=src_mail+'nothing worth taking.'+mail_end
    msg1=src_mail+'SA-58, M4A1. On the way out they wrecked your Front door (Reinforced to Plain).'+mail_end
    msg2=src_mail+'AK-74. On the way out they wrecked your Vents (level 3 to level 2).'+mail_end
    require(all(r['match_mode'] in ('template','segment','segment_template') for r in npc),'mail rule modes')
    for msg,expect in ((msg0, 'nothing worth taking'),(msg1,'Front door'),(msg2,'Vents')):
        require(msg.startswith(src_mail) and msg.endswith(mail_end) and expect in msg,'mail synthetic input')
        primary=simulate_template(npc[0],msg) or simulate_template(npc[1],msg)
        require(primary and '네 은신처' in primary,'NPC source template does not match')
        for r in npc[2:]:
            if r['match_mode']=='segment':
                primary=primary.replace(r['source'],r['translation'])
            elif r['match_mode']=='segment_template':
                pat=re.escape(r['source'])
                pat=pat.replace('\\{was\\}',r'(?P<was>.+?)').replace('\\{now\\}',r'(?P<now>.+?)')
                match=re.search(pat,primary,re.S)
                if match:
                    value=r['translation']
                    for k,v in match.groupdict().items(): value=value.replace('{'+k+'}',v)
                    primary=primary[:match.start()]+value+primary[match.end():]
        require('nothing worth taking' not in primary and 'Front door (' not in primary and 'Vents (' not in primary,'wrecked dynamic fragment left untranslated')
        require('SA-58' in primary if 'SA-58' in msg else True,'item name altered')
    addon=(ROOT/'src/Plugin.cs').read_text('utf-8')
    hook=(ROOT/'src/HideoutLastStandDefeatHooks.cs').read_text('utf-8')
    servermod=(ROOT/'server-src/SPT_Mod_Korean_Server/Mod.cs').read_text('utf-8')
    translator=(ROOT/'server-src/SPT_Mod_Korean_Server/MessageTranslator.cs').read_text('utf-8')
    for token in ('BuildCopy','GetComponentsInChildren<TMP_Text>(true)','copyField.GetValue(null)','GetRawConstantValue()',
                  'AfterBuildCopy(bool __result)','Patch(method, postfix:','Apply(state)','RefreshLanguage()',
                  'Disable()','state.Source','state.Applied','state.OriginalFont'):
        require(token in hook,'defeat TMP route missing '+token)
    require('GUI.Button' not in hook and 'SiegeState.Banner' not in hook,'hook controls or network payload modified')
    for token in ('HideoutLastStandDefeatHooks.Enable(', 'HideoutLastStandDefeatHooks.Disable()',
                  'HideoutLastStandDefeatHooks.RefreshLanguage()','hideoutLastStandDefeatHarmony?.UnpatchSelf()'):
        require(token in addon,'client lifecycle missing '+token)
    require('MailSendService.SendDirectNpcMessageToPlayer' in servermod and 'Mod.BeforeMessage' not in servermod, 'unexpected source mail route')
    require('translator.Translate(__1, __3, CultureRegistry.Get(__0))' in servermod or 'translator.Translate(__1, __3, CultureRegistry.Get(__0))' in servermod.replace('__3 = ','') or 'translator.Translate(__1, __3, CultureRegistry.Get(__0));' in servermod, 'NPC translate not wired')
    require('TranslateServerMessage(__0, ref __1)' in servermod and 'serverMessageRows.Add(row)' in translator,'SYSTEM translate not wired')
    require('npc_messages' in translator and 'rowsByTrader' in translator,'NPC profile routing missing')
    print('OK: R004 32 defeat-screen UI + 8 Prapor mail + 1 SYSTEM rule, R001–R003 intact; static routes, samples, lifecycle')

if __name__=='__main__':main()
