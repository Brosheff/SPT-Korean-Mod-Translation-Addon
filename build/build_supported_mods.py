"""Generate the user-facing support list from current translation data.

Aliases below identify the same mod across locale/UI/F12 profiles. They are
documentation metadata only and never change runtime profile IDs or mod credits.
"""
import json
import re
from pathlib import Path
from profile_metadata import recorded_version

ROOT = Path(__file__).resolve().parents[1]
# Exact config filenames -> stable mod_id, or readable F12-only name.
CONFIG = dict(line.split('|', 1) for line in '''aero.binocularads|Aero.BinocularADS
BodyCamera|BodyCamera
com.automaticweaponsmith|com.automaticweaponsmith
com.fums.bettercursors|Fums-BetterCursors
viniHNS.CursedThings|viniHNS.CursedThings
com.dvize.Donuts|com.dvize.Donuts.UI
jrs.hideoutinteriors|jrs.hideoutinteriors
jrs.hideoutextensions|jrs.hideoutextensions
praedlab.hideoutposters|praedlab.hideoutposters
7Bpencil.TransparentSights|smallui.transparentsights
7Bpencil.WeaponCamoAndStickers|7Bpencil.WeaponCamoAndStickers.UI
com.mybutthasarash.nomagazinecamo|com.mybutthasarash.nomagazinecamo
com.odt.enginefixes|com.odt.enginefixes
com.odt.telemetry|com.odt.telemetry
com.runrunromeo.scopeglassplay|Scope Glassplay
com.manimal.scourge|com.manimal.scourge
com.tarkovacola.server|com.tarkovacola.server
com.lovedoctor.akula|com.lovedoctor.akula
bastudio.thatslit|bastudio.thatslit
bastudio.thatslit.sync|bastudio.thatslit.sync
com.20fpsguy.parmesan|Parmesan - Partizan Rework
com.20fpsguy.backpackgunslot|Backpack Gun Slot
com.20fpsguy.mp7extendedmag|com.20fpsguy.mp7extendedmag
team.aminus.m7-prism.client|team.aminus.m7-prism
com.hj.improvedtabui|com.hj.improvedtabui
com.dmnv.bettertacticaldeviceshandling|Better Tactical Devices Handling
scopehandjob.spt416|Scope Handjob
com.matsix.aosix|AOSix
com.matsix.fogsix|FogSix
com.matsix.pomsix|POMSix
com.matsix.reflectsix|ReflectSix
com.matsix.tracesix|TraceSix
com.fums.transmogged|com.fums.transmogged
com.itsripper.ripperscasino|com.itsripper.ripperscasino
ciallo.BetterThermalNightVision|Better Thermal & Night Vision
com.custom.flashlightmodifier|Better Flashlights
com.pein.headshotdarkness|Headshot Darkness
com.pein.attachmentscrolling|Scrollable Attachments
com.softwyx.lootinvicinity|Loot In Vicinity
com.acidphantasm.accessibilityindicators|com.acidphantasm.accessibilityindicators
com.acidphantasm.botplacementsystem|BotPlacementSystem
com.acidphantasm.brightlasers|Bright Lasers
com.acidphantasm.previewsizer|Preview Sizer
com.alanyung-yl.holstereverything.f12config|smallui.holstereverything
com.Amanda.Graphics|AmandsGraphics
com.awnova.raidsettingsskipper|Fika Raid Settings Skipper
com.blackhawk.dynamicmapsextended|Dynamic Maps Extended
com.borkel.nvgmasks|Realistic NVG
com.c11.tn4client|mod_700ec7e0d1d4
com.chazut.orbit|ORBIT
com.choochoo.tradermodding|ChooChoo.TraderModding
com.cj.useFromAnywhere|smallui.useitemsanywhere
com.danw.questingbots|QuestingBots
com.danw.questingbotscustombotgenexample|QuestingBots
com.dark.btrlightkeeperskipper|com.dark.btrlightkeeperskipper
com.dark.bd.directorate|com.dark.bd.directorate
com.deadlauncher.FlexibleBuilds|Flexible Builds
com.flir.increaselookdirection|Increase Look Direction
com.fontaine.fovfix|Fontaine's FOV Fix
com.fontaine.spt-plates-overhaul|Plates Overhaul
com.fontaine.spt-realism-common-lib|smallui.realismcurveeditor
com.fontaine.spt-stance-overhaul|com.fontaine.spt-stance-overhaul
com.pappysmokepole.tacticalselector|com.pappysmokepole.tacticalselector
com.sankese.malorian3516|SankeseArms
com.yama.stanceweaponexclude|SankeseArms
com.harmonyzt.breakoutoutlines|Breakout Outlines
com.harmonyzt.underfire|com.harmonyzt.underfire
com.harmonyzt.winteroutbreak|com.harmonyzt.winteroutbreak
com.harmonyzt.BringBackConcussion|Bring Back Concussion
com.harmonyzt.MusicExtender|Music Extender
com.hysocs.adaptivebotculling|Adaptive Bot Culling
com.hysocs.cinekit|smallui.cinekit
com.hysocs.ragdollkinetics|Ragdoll Kinetics
com.hysocs.traumacore|smallui.traumacore
com.inku.inspectionlessmalfsreborn|Inspectionless Malfunctions Reborn
com.janky.hollywoodfx|HollywoodFX
com.jbobyh.itempreviewqol|ItemPreviewQoL
com.kaeno.TraderScrolling|Trader Scrolling
com.lacyway.ch|Continuous Healing
com.lacyway.csf|QuickSellFlea
com.lacyway.hanb|Hands Are Not Busy
com.lennoxp90.coti|mod_3b2b877cc80c
com.lennoxp90.mapvariants|smallui.mapvariants
com.liquidwarp.armorexpert|smallui.armorexpert
com.liquidwarp.munitionsexpert|smallui.munitionsexpert
com.manimal.csgas|mod_846ff7f03e30
com.manimal.icebreaker.fika|Icebreaker
com.manimal.icebreaker|Icebreaker
com.manimal.interchange|mod_69c5ddfe1691
com.manimal.labsboiler|Manimal's Labs Boiler
com.manimal.lighthouse|mod_3cd5f301d815
com.manimal.terminal|com.manimal.terminal
com.manimal.questbriefingapi|smallui.questbriefingapi
com.maschine.AutoCorpseSearch|Auto Corpse Search
com.maschine.ArenaMode|com.maschine.ArenaMode
com.maschine.EasyMounting|Easy Mounting
com.maschine.UnloadAllMagazines|UnloadAllMagazines
com.maschine.WeaponBuilderSearch|smallui.weaponbuildersearch
com.morebotsapi.tacticaltoaster|MoreBotsAPI
com.moxxaart.hideoutcrafttabs|com.moxxaart.hideoutcrafttabs
com.moxopixel.hideoutshootout|Hideout Shootout
com.moxopixel.menuoverhaul|smallui.menuoverhaul
com.mpstark.dynamicmaps|DynamicMaps
com.mpstark.PlayerEncumbranceBar|Player Encumbrance Bar
com.mybutthasarash.betterbepinex|BetterBepInEx
com.mybutthasarash.sptcasino|com.mybutthasarash.sptcasino
com.mybutthasarash.platedurability|com.mybutthasarash.platedurability
com.mybutthasarash.forecaster|com.mybutthasarash.forecaster
com.mybutthasarash.mercy|Mercy
com.mybutthasarash.smoker|com.mybutthasarash.smoker
com.m98b.movableghillie|com.m98b.rifle
com.nicotine.client|Nicotine
com.amos.wristaccessories|com.amos.wristaccessories
com.ozen.continuousloadammo|ContinuousLoadAmmo
com.ozen.foldables|com.ozen.foldables
com.ozen.magcheckinterrupt|MagCheckInterrupt
com.pein.battleambience|Battle Ambience
com.pein.camerarecoilmod|Recoil Rework
com.pein.shadowflickerfix|Shadow Flicker Fix
com.ruafcomehome.tacticaltoaster|com.ruafcomehome.tacticaltoaster
com.samc137.aishi|com.samc137.aishi
ajdj100.pressurepads|PressurePads
com.samc137.isbsofextras|com.samc137.isbspecialforces
com.samc137.ISBinfo|com.samc137.isbspecialforces
com.samc137.isbspecialforces|com.samc137.isbspecialforces
com.sage.advancedmovement|Advanced Movement
com.sage.incendiarygrenade|com.sage.incendiarygrenade
com.sage.tutorialbackport|com.sage.tutorialbackport
com.shaneeexd.thequartermaster|TheQuartermaster
com.Shibatsu.DynamicExternalResolution|Dynamic External Resolution
com.smajlec.lights|Smajlec Lights
com.smajlec.stamina|Smajlec Stamina
com.sora.visitapi|com.sora.visitapi
com.suomi.makshepard.smprt|source3.suomi_prt
com.Tangh.CookingGrenades|CookingGrenades
com.tarkin.doordash|DoorDash
com.tarkin.hideoutcat|smallui.hideoutcat
com.tarkin.huir|smallui.hideoutuirevamp
com.terkoiz.freecam|Freecam
com.terkoiz.skipper|smallui.skipper
com.Tetris.DeHazardifier|DeHazardifier
com.trenchfoot.beltslot|mod_b776e1dd87a1
com.tyfon.autodeposit|Auto Deposit
com.tyfon.autorun|Auto Run
com.tyfon.uifixes|UIFixes
com.tyfon.weaponcustomizer|WeaponCustomizer
com.tyfon.wikilinks|smallui.wikilinks
com.tylevo.tacticalservicescontrol|com.tylevo.tacticalservicescontrol
de.tosox.dynamicitemweights|Dynamic Item Weights
com.vinihns.makeMedsGreatAgain|Make Meds Great Again!
com.vinihns.makeshotgunsgreatagain|source3.make_shotguns_great_again
com.vultify.nvgsightdimmer|NVG Sight Dimmer
com.wtt.armory|mod_51b0c77c9951
com.wtt.cag|com.wtt.cag
com.wtt.commonlib|smallui.wttcommonlib
com.yann.montretactique|com.yann.montretactique
com.kennerz.perkbeverages|com.kennerz.perkbeverages
com.kennerz.paphideoutmodule|com.kennerz.paphideoutmodule
com.kennerz.raygun|com.kennerz.raygun
com.kennerz.thundergun|com.kennerz.thundergun
com.kennerz.zmcore|com.kennerz.zmcore
com.minesettimi.territories|com.minesettimi.territories
dev.oogabooga.spt-vagabond|Vagabond
ekky.raidreview|RaidReview
flir.iof|InventoryOrganizingFeatures
hazelify.BushWhackerStandalone|BushWhacker Standalone
hazelify.StanceSync|StanceSync
HealingAutoCancel|Makes Healing Less Dumb
katrin0522.FastSellInFlea|FastSellInFlea
Mattexe.BossNotifier|BossNotifier
me.skwizzy.lootingbots|Looting Bots
me.sol.sain|smallui.sain
moxopixel.advanced.modding.lights|Advanced Modding Lights
xyz.drakia.quickmovetocontainer|Quick Move To Container
xyz.drakia.Sense|Sense
xyz.drakia.waypoints|Waypoints
jrs.k9companion|jrs.k9companion
team.aminus.thejudge.client|team.aminus.thejudge
team.aminus.arges.client|team.aminus.arges
team.aminus.hoxton.client|team.aminus.hoxton
itsripper.stripperclips|itsripper.stripperclips.server
jrs.hideoutsiege|jrs.hideoutsiege
xyz.pit.fireteam|pitfireteam.trader.locale'''.splitlines())

def load(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def read_version(doc, path):
    """Release metadata only; never use this as evidence of runtime compatibility."""
    try:
        return recorded_version(doc) or '미확인'
    except ValueError as exc:
        raise ValueError(f'{path}: {exc}') from exc


def show_version(entry):
    """Do not hide different recorded versions for locale and F12 profiles."""
    versions = entry['versions']
    distinct = {v for _, _, v in versions}
    if len(distinct) == 1:
        return next(iter(distinct))
    # Usually a mod uses one version for both. If they differ, display both.
    grouped = {'번역': set(), 'F12': set()}
    for kind, _filename, value in versions:
        grouped[kind].add(value)
    if all(len(values) <= 1 for values in grouped.values()):
        return ' / '.join(f'{kind} {next(iter(grouped[kind]))}' for kind in ('번역','F12') if grouped[kind])
    # Explicit per-file labels if several plugins of the same kind target different versions.
    return ' / '.join(f'{kind}({name}) {value}' for kind, name, value in versions)


def render_supported_mods(root=ROOT):
    mods = {}
    for p in sorted((root/'translations').glob('*.json')):
        doc=load(p)
        channels={c:rs for c,rs in doc['channels'].items() if c!='reference_only' and any(r.get('enabled', True) for r in rs)}
        if not channels: continue
        scopes=[]
        if any(c in channels for c in ('locale','locale_source_fallback','locale_clone_suffix')): scopes.append('로케일')
        if any(c in channels for c in ('small_ui','custom_ui','map_content','locale_additions','coti_dpad','ui_literals','external_ui_literals','equipment_placements','horse_racing_ui','casino_war_ui','dialogs','raygun_ui','thundergun_ui','ammo_ui','stats_ui','interactions','x2_description')): scopes.append('UI')
        if any(c in channels for c in ('notifications','notification_terms','error_screens','server_errors')): scopes.append('알림·오류')
        if any(c in channels for c in ('npc_messages','server_messages')): scopes.append('직접 메시지')
        mods[doc['mod_id']]={'name':doc['mod_name'].replace(' (상인정보만 번역)',''),'scope':scopes,'files':[p.relative_to(root).as_posix()],'versions':[('번역',p.name,read_version(doc,p))]}
    config_files=[p for p in sorted((root/'config-ui').glob('*.json')) if not p.name.startswith('_')]
    for p in config_files:
        assert p.stem in CONFIG, 'Review the identity of new config profile: '+p.name
        doc=load(p)
        assert doc.get('entries') or doc.get('categories'), 'Empty configuration profile: '+p.name
        key=CONFIG[p.stem]
        entry=mods.setdefault(key,{'name':key,'scope':[],'files':[],'versions':[]})
        if 'F12 설정' not in entry['scope']: entry['scope'].append('F12 설정')
        entry['files'].append(p.relative_to(root).as_posix())
        entry['versions'].append(('F12',p.name,read_version(doc,p)))
    pit=mods['pitfireteam.trader.locale']
    for lang in ('krx','kren'):
        p=root/'native-locales'/'pitfireteam'/(lang+'.json')
        assert p.exists()
        pit['files'].append(p.relative_to(root).as_posix())
    pit['scope'].insert(1,'자체 UI 언어팩')
    # Tarkova-Cola: R013 expands native client language (Data.S/FinalTexts.S/Cfg.Texts)
    # without replacing the F12-only language selector profile registered above.
    cola = root/'native-locales'/'tarkovacola'/'client'/'kr.json'
    if cola.exists():
        entry = mods.setdefault('com.tarkovacola.server', {
            'name': 'Tarkova-Cola', 'scope': [], 'files': [], 'versions': [],
        })
        entry['name'] = 'Tarkova-Cola'
        if 'UI' not in entry['scope']:
            entry['scope'].insert(0, 'UI')
        entry['files'].append(cola.relative_to(root).as_posix())
        entry['versions'].append(('번역', cola.name, '4.0.2'))
    server_cola = root/'native-locales'/'tarkovacola'/'server'/'kr.json'
    if server_cola.exists():
        data = json.loads(server_cola.read_text(encoding='utf-8-sig'))
        sources, texts = data['sources'], data['texts']
        assert len(sources) == len(texts) == 482 and sources.keys() == texts.keys(), (
            'Tarkova-Cola server native locale source mismatch')
        entry = mods['com.tarkovacola.server']
        if '로케일' not in entry['scope']:
            entry['scope'].append('로케일')
        entry['files'].append(server_cola.relative_to(root).as_posix())
        entry['versions'].append(('번역', server_cola.name, '4.0.2'))
    # Keep the combined Tarkova-Cola scope in its established public order.
    if 'com.tarkovacola.server' in mods:
        entry = mods['com.tarkovacola.server']
        entry['scope'] = [name for name in ('UI', 'F12 설정', '로케일', '직접 메시지') if name in entry['scope']]
    notes={
        'mod_b03daac1dc68':'상인 정보만 번역',
        'DynamicMaps':'전용 UI 훅은 1.2.1 대상',
        'QuestingBots':'Custom Bot Generation Example 설정 포함',
        'Icebreaker':'Fika 연동 설정 포함',
        '7Bpencil.WeaponCamoAndStickers.UI':'Equipment Stickers 관련 UI 포함',
        'jrs.hideoutinteriors':'인게임에서 일부 장식물 이름·분류의 영어 표시가 확인되어 후속 보완 예정',
        'smallui.sain':'에디터 UI 및 F12 설정',
        'BodyCamera':'F8 자체 메뉴 번역 416개(1.1.0 전용 훅 소스 대응), F12 설정 135/135개(10개 분류) 및 BetterBepInEx 1.0.4 숨김 설정 번역 훅 소스 대응. 최신 누적 소스의 C# 재빌드는 별도 확인 필요. 사용자 인게임 점검에서 문제 미발견(세부 F8/F12 전수 점검 범위는 미확인)',
        'com.tarkovacola.server':'클라이언트 자체 언어팩 933개 고유 문구 키 및 F12 설정 59개 표시 지원. 서버 업적 127종·아이템/무기 76종 로케일 482개, VisitAPI 조건부 스토리 퀘스트 10개(비공백 97개), 시스템 우편 3종의 번역 데이터 추가. 사용자 인게임 점검에서 문제 미발견(모든 화면·조건의 전수 검증은 별도)',
    }
    main_rows=sorted((k for k,v in mods.items() if v['scope']!=['F12 설정']),key=lambda k:mods[k]['name'].casefold())
    f12_rows=sorted((k for k,v in mods.items() if v['scope']==['F12 설정']),key=lambda k:mods[k]['name'].casefold())
    version=re.search(r'<Version>(.*?)</Version>',(root/'SPT_Mod_Korean_Addon.csproj').read_text(encoding='utf-8-sig')).group(1)
    lines=[f'# 번역 지원 모드 목록 — {version}','','SPT 4.1.6용 SPT Mod Korean Addon의 현재 데이터 기준 목록입니다. 부모 모드 SPT Korean Project - Locale Patcher가 필요합니다.','',
        f'**총 {len(mods)}개 지원 항목**: 게임 내 텍스트·UI·메시지 등을 지원하는 {len(main_rows)}개와 F12 설정만 지원하는 {len(f12_rows)}개입니다. 같은 모드의 클라이언트·서버·연동 구성요소는 한 항목으로 묶었습니다. Weapon Camo & Stickers와 Equipment Stickers처럼 함께 처리하는 관련 모드 묶음도 있으므로 개별 플러그인 수와 다릅니다.','',
        '목록에 있다는 것은 아래 범위의 번역 데이터가 있다는 뜻이며, 해당 모드의 모든 문장·모든 버전을 완역했다는 뜻은 아닙니다. 실제 적용은 모드 버전, 원문 일치, 기존 훅의 지원 범위에 따라 달라집니다.','',
        '**모드 버전**은 번역/F12 프로필의 `mod_version`에 기록된 관리용 버전입니다. 공식 사이트에서 조회한 값도 포함되어 있으며 해당 버전의 인게임 적용이 검증됐다는 뜻은 아닙니다. 일반 번역과 F12 기록이 다르면 두 버전을 각각 표시합니다.','',
        '- **로케일**: 해당 모드에 등록된 아이템·의류·퀘스트·상인·업적 등의 텍스트. 모든 모드가 이 종류를 전부 포함하는 것은 아닙니다.',
        '- **UI**: 등록된 버튼·툴팁·에디터·지도·팝업 등.',
        '- **알림·오류**: 등록된 화면 알림과 오류 문구.',
        '- **직접 메시지**: 등록된 NPC/시스템 직접 메시지. 이미 저장된 우편이 소급 번역된다는 뜻은 아닙니다.',
        '- **F12 설정**: 설정 이름·설명·분류·선택지. 모드 전체 UI 번역을 뜻하지 않습니다.','',
        '## 게임 내 번역 지원','','| 모드 | 모드 버전 | 번역 범위 | 비고 |','| --- | --- | --- | --- |']
    for k in main_rows:
        v=mods[k];lines.append(f"| {v['name']} | {show_version(v)} | {', '.join(v['scope'])} | {notes.get(k,'')} |")
    lines+=['','## F12 설정만 번역하는 모드','','아래 모드의 게임 내 UI·대사까지 번역한다고 안내하지 않습니다.','','| 모드 | 모드 버전 |','| --- | --- |']
    lines += [f"| {mods[k]['name']} | {show_version(mods[k])} |" for k in f12_rows]
    lines+=['','## 참고','','표에 기재된 범위는 해당 모드에서 지원하는 한국어 번역의 종류를 뜻합니다. 각 모드의 모든 영어 문장·모든 버전을 지원한다는 의미는 아닙니다. 웹 UI 전체 번역은 보장하지 않습니다.']
    return '\n'.join(lines)+'\n'


def main():
    output = render_supported_mods()
    (ROOT/'note').mkdir(parents=True, exist_ok=True)
    (ROOT/'note'/'번역지원모드목록.md').write_text(output, encoding='utf-8')
    print(f'Support list regenerated with mod_version metadata: {len(output.splitlines())} lines.')


if __name__=='__main__': main()
