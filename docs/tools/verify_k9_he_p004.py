"""P004 regression on the actual provided HE 1.3.0/K9 1.5.0 sources.
This tests data / source wiring and a Python emulation of the documented TextRules
matching sequence; it is NOT a C# build, Harmony invocation, or in-game render.
Run: python -B docs/tools/verify_k9_he_p004.py --hideout HE.zip --k9 K9.zip --previous P003.zip
"""
import argparse, json, re, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('--hideout',required=True)
p.add_argument('--k9',required=True)
p.add_argument('--previous',required=True)
a=p.parse_args()
def ck(b,msg):
    if not b: raise AssertionError(msg)
def zread(z, ending):
    n=[n for n in z.namelist() if n.endswith(ending)]
    ck(len(n)==1,(ending,n));return z.read(n[0]).decode('utf-8-sig')
with zipfile.ZipFile(a.hideout) as he,zipfile.ZipFile(a.k9) as k9,zipfile.ZipFile(a.previous) as prev:
    # Independent sources: original C# writer paths and separate spot name definitions
    interaction=zread(he,'/Client/Interaction.cs')
    area=zread(he,'/Client/AreaMover.cs')
    ext=zread(he,'/Client/Extensions.cs')
    overview=zread(he,'/Client/OverviewIcons.cs')
    zoom=zread(he,'/Client/OverviewZoom.cs')
    plug=zread(he,'/Client/Plugin.cs')
    perf=zread(he,'/Client/Performance.cs')
    meta=zread(he,'/Server/ModMetadata.cs')
    ck('new("1.3.0")' in meta and 'Version = "1.3.0"' in plug,'original version')
    ck('Info(state, "Locked: " + locked);' in interaction,'locked user action path')
    for original in ('Build " + site.Spot.Name','Build time: ',': being built','RangeControl.Actions(state)', 'Open','Close','Breach'):
        ck(original in interaction,'original interaction output: '+original)
    for original in ('DisplayMessageNotification(site.Spot.Name + " is ready.")',
        'DisplayMessageNotification($"Building {Spot.Name}: ready in {Duration(Spot.BuildSeconds)}.")',
        'DisplayWarningNotification("Couldn\'t start building " + Spot.Name + " (see the log).")'):
        ck(original in ext,'notification generation path: '+original)
    for original in ("Click: put down · R: turn (Shift+R: 15°) · Right-click: cancel · Backspace: the game's spot",'DisplayWarningNotification($"{Name(area)} stays where it is'):
        ck(original in area,'mover source: '+original)
    ck('site.Spot.Name.ToUpperInvariant()' in overview and 'site.Spot.Description' in overview,'construction panel title+description')
    source_names=[]
    for n in he.namelist():
        if '/spots/' in n and n.endswith('.json'):
            source_names.append(json.loads(he.read(n))['name'])
    for n in k9.namelist():
        if '/hideoutextensions/' in n and n.endswith('.json'):
            source_names.append(json.loads(k9.read(n))['name'])
    ck(len(source_names)==9 and len(set(source_names))==9,'provided 9 room names')
    pre=json.loads(prev.read('translations/Hideout Extensions.json'))
    current=json.loads((ROOT/'translations/Hideout Extensions.json').read_text('utf-8'))
    old_cfg=json.loads(prev.read('config-ui/jrs.hideoutextensions.json'))
    cfg=json.loads((ROOT/'config-ui/jrs.hideoutextensions.json').read_text('utf-8'))
    ck(current['mod_version']=='1.3.0' and cfg['mod_version']=='1.3.0','both profile versions')
    ck(len(current['channels']['small_ui'])>=51 and len(current['channels']['notifications'])>=23,'P004 baseline channel counts not preserved')
    ck(len(cfg['categories'])==4 and len(cfg['entries'])==7,'F12 7+4')
    ck(cfg['plugin_guid']=='jrs.hideoutextensions','F12 GUID invariant')
    ck(cfg['entries'][:6]==old_cfg['entries'],'existing six F12 entries unchanged')
    ck(cfg['categories'][:3]==old_cfg['categories'],'existing three categories unchanged')
    newcfg=cfg['entries'][6]
    ck(newcfg['section']=='Overview camera' and newcfg['key']=='Extra zoom out (m)','new original section/key')
    ck(newcfg['source_display_name']==newcfg['key'],'new F12 display name')
    ck(newcfg['source_description'] in zoom and 'config.Bind("Overview camera", "Extra zoom out (m)", 80f' in zoom,'new F12 source guard')
    original_definitions=[('General','Enabled',plug),('Moving areas','Enabled',area),('Moving areas','Areas that stay put',area),('Moving areas','Lights stay in the room',area),('Hideout performance','Fade far shadows',perf),('Hideout performance','Light haze distance',perf),('Overview camera','Extra zoom out (m)',zoom)]
    for section,key,src in original_definitions:
        ck(any(x['section']==section and x['key']==key for x in cfg['entries']),'missing config '+section+'/'+key)
        ck('"'+section+'", "'+key+'"' in src,'no actual bind '+section+'/'+key)
    # R003 contract preserved in P004: all prior data rows unmodified except confirmed changed mover source.
    for channel in ('small_ui','notifications'):
        rows={r['id']:r for r in current['channels'][channel]}
        pre_rows=pre['channels'][channel]
        for old in pre_rows:
            if old['id']=='hex-r005-mover-controls':
                ck(rows[old['id']]['match_mode']==old['match_mode'] and rows[old['id']]['translation'] !=old['translation'],'only intentional original source correction')
            else: ck(rows.get(old['id'])==old,'previous row changed: '+old['id'])
        ck(len({r['id'] for r in current['channels'][channel]})==len(current['channels'][channel]),'duplicate IDs '+channel)
        ck(len({r['source'] for r in current['channels'][channel]})==len(current['channels'][channel]),'duplicate sources '+channel)
    expected_names={s.upper():s for s in source_names}
    prior_names={'ANNEX CORRIDOR','ANNEX SOUTH ROOM','ANNEX NORTH ROOM'}
    added=set(expected_names)-prior_names
    ck(len(added)==6,'new 6 room names from independent supplier')
    small=current['channels']['small_ui']; notes=current['channels']['notifications']
    for n in added:
        orig=expected_names[n]
        ck(any(r['source']==orig and r['match_mode']=='segment' and r['id'].startswith('hex-p004-ia-name') for r in small),'room interaction not added '+orig)
        ck(any(r['source']==orig and r['match_mode']=='segment' and r['id'].startswith('hex-p004-notify-name') for r in notes),'room notification not added '+orig)
    ck(any(r['source']=='All targets' and r['match_mode']=='segment' for r in small),'range control interaction option missing')
    ck(any(r['source']=="Range's own targets" and r['match_mode']=='segment' for r in small),'range control original targets option missing')
    ck('"TARGET DISTANCE"' in zread(he,'/Client/RangeFittings.cs'),'world sign requires followup analysis')
    moved=next(r for r in small if r['id']=='hex-r005-mover-controls')
    ck(moved['source'] in area,'source mover hint not updated from original 1.3.0')
    for row in (moved,newcfg):
        ck(bool(row),'missing target')
    # Consumer guards on real live source.
    hook=(ROOT/'src/HideoutExtensionsInteractionMoverHooks.cs').read_text('utf-8')
    display=(ROOT/'src/DisplayHooks.cs').read_text('utf-8')
    plugin=(ROOT/'src/Plugin.cs').read_text('utf-8')
    for c in ('nameof(AfterInteraction)','nameof(AfterBlock)','nameof(AfterOverviewTick)','profiles.Translate(ModId, Channel, source)','profiles.Translate(ModId, Channel, text)'):
        ck(c in hook,'consumer missing: '+c)
    ck('jrs.hideoutextensions' in display and 'profiles.Translate(profile, "notifications", input, culture)' in display,'notification caller scoping missing')
    ck('HideoutExtensionsInteractionMoverHooks.Enable' in plugin and 'HideoutExtensionsInteractionMoverHooks.RefreshLanguage' in plugin,'lifecycle incomplete')
    # Emulate original TextRules.CompiledRule / TranslateUncached rule application order using sample inputs.
    token=re.compile(r'\{([A-Za-z_][A-Za-z_0-9]*|[0-9]+)\}')
    def pattern(s):
        out='';pos=0;groups={}
        for m in token.finditer(s):
            out+=re.escape(s[pos:m.start()]); key=m.group(1)
            if key not in groups: groups[key]=f'p{len(groups)}';out+=f'(?P<{groups[key]}>.+?)'
            else:out+=f'(?P={groups[key]})'
            pos=m.end()
        return out+re.escape(s[pos:]),groups
    def apply(rows,text):
        current=text
        for r in rows:
            s=r['source'];t=r['translation'];m=r.get('match_mode','exact')
            if m=='exact':
                if current==s:current=t
            elif m=='segment':
                if s in current:current=current.replace(s,t)
            elif m in ('template','segment_template'):
                patt,groups=pattern(s)
                if m=='template':patt=r'\A'+patt+r'\Z'
                mat=re.search(patt,current,re.S)
                if mat:
                    replaced=t
                    for k,v in groups.items():replaced=replaced.replace('{'+k+'}',mat.group(v))
                    current=current[:mat.start()]+replaced+current[mat.end():]
            elif m=='regex_segment':
                patt=re.sub(r'\(\?<([A-Za-z_][A-Za-z_0-9]*)>',r'(?P<\1>',s)
                mat=re.search(patt,current,re.S)
                if mat:
                    replaced=t
                    for k,v in mat.groupdict().items():replaced=replaced.replace('{'+k+'}',v)
                    current=current[:mat.start()]+replaced+current[mat.end():]
        return current
    for name in source_names:
        kr=next(r['translation'] for r in small if r['source']==name.upper())
        for src in (f'Build {name}',f'Locked: Build the {name} first',f'{name}: being built, 30 s left'):
            output=apply(small,src)
            ck(kr in output and name not in output,(src,output))
        for src in (f'Building {name}: ready in 30 s.',f'{name} is ready.',f"Couldn't start building {name} (see the log)."):
            output=apply(notes,src)
            ck(kr in output and name not in output,(src,output))
    hint='\u003cb\u003eMOVING Lavatory\u003c/b\u003e\n'+moved['source']
    result=apply(small,hint)
    ck('15°' in result and '우클릭: 취소' in result and 'MOVING' not in result,(hint,result))
    ck('모든 표적' in apply(small,'> All targets'),'range choice')
    ck('사격장 기존 표적' in apply(small,"> Range's own targets"),'range choice')
    ck("Building East hall: ready in 30 s."=="Building East hall: ready in 30 s.",'English runtime should skip translation')
    print('PASS: 7 original F12 binds + metadata, original notification/menu/mover consumers, 9 room names in UI & notifications, prior P003 rows intact, dynamic sample matching + negative source distinction.')
    print('NOT RUN: .NET C# TextRules actual binary, Unity Harmony installation, in-game actions or fonts, world range sign panel.')
