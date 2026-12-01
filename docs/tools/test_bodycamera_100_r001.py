"""R001: standalone static evidence; not a C# runtime/UI test."""
from pathlib import Path
import json, re, sys
ROOT=Path(__file__).resolve().parents[2]
ORIG=Path(sys.argv[1] if len(sys.argv)>1 else '/mnt/data/bodycam_r001_build/upstream/BodyCamera-1.0.0')
menu=(ORIG/'BodyCamMenu.cs').read_text(encoding='utf-8-sig')
ui=(ORIG/'BodyCamMenuText.cs').read_text(encoding='utf-8-sig')
origplugin=(ORIG/'Plugin.cs').read_text(encoding='utf-8-sig')
hook=(ROOT/'src/BodyCameraMenuHooks.cs').read_text()
plugin=(ROOT/'src/Plugin.cs').read_text()
profile=json.loads((ROOT/'translations/BodyCamera.json').read_text())
assert profile['mod_id']=='BodyCamera' and profile['mod_version']=='1.0.0'
assert '[BepInPlugin("BodyCamera", "BodyCamera", "1.0.0")]' in origplugin
assert 'class BodyCamMenu' in menu and 'BodyCamMenu.OnGUI()' in origplugin
assert 'if (Click(tr) && !on)' in menu and 'if (Click(reset))' in menu
assert 'string title = grp[lang == 0 ? 0 : 1]' in menu
assert 'TextW(resetText,' in menu and 'Text(resetText,' in menu
prefix=ui.split('internal static readonly Dictionary<string, string[]> Tabs')[1].split('internal static readonly Dictionary<string, string[][]> Groups')[0]
suffix=ui.split('internal static readonly Dictionary<string, string[][]> Groups')[1].split('internal static readonly string[] Close')[0]
pairs=lambda txt: re.findall(r'new\[\]\s*\{\s*"([^"\n]*)"\s*,\s*"([^"\n]*)"',txt)
tabs=pairs(prefix); groups=pairs(suffix)
assert len(tabs)==10 and len(groups)==37
rows=profile['channels']['small_ui']; mapping={r['source']:r['translation'] for r in rows}
assert len(rows)==len(mapping) and all(r['match_mode']=='exact' for r in rows)
for ru,en in tabs+groups:
 if not en:continue
 assert en in mapping, ('missing English source',en)
 assert ru in mapping, ('missing Russian source',ru)
 assert mapping[ru]==mapping[en], (en,ru)
for src,expected in {'General':'일반','Основное':'일반','RESET':'초기화','СБРОС':'초기화',
                     'SURE?':'초기화 확인?','ТОЧНО?':'초기화 확인?','CLOSE':'닫기',
                     'CAMERA':'카메라','КАМЕРА':'카메라','Weapon':'무기','Оружие':'무기'}.items():
 assert mapping[src]==expected,(src,mapping.get(src))
assert len(rows)>=100
# Only F8 drawing helpers are patched; no BodyCamOverlay/recording/ConfigEntry modifications.
for needle in ('private const string MenuTypeName = "BodyCamera.BodyCamMenu";',
               'private const string PluginGuid = "BodyCamera";',
               'private const string PluginVersion = "1.0.0";',
               'menu.GetMethod("Text"', 'menu.GetMethod("TextW"',
               'menu.GetMethods(PrivateStatic)', 'ref string s',
               'ImguiFontCompat.SetStyleFont', 'ImguiFontCompat.CreateOSFont',
               'translatingThisLabel', 'LocaleMode.IsKoreanCulture',
               'profiles.Translate(ProfileId, Channel, s, LocaleMode.Korean)'):
 assert needle in hook,needle
for forbidden in ('BodyCamOverlay.','_entries.Set','CfgLanguage.Value =','TextMeshPro','HarmonyPatchAll','ConfigEntryBase.BoxedValue ='):
 assert forbidden not in hook,forbidden
assert plugin.count('BodyCameraMenuHooks.Enable(')==1
assert plugin.count('BodyCameraMenuHooks.Disable();')==2  # Start catch and OnDestroy
assert plugin.count('bodyCameraMenuHarmony?.UnpatchSelf();')==2
assert 'Owner' not in hook or 'UnpatchSelf' in hook
assert 'Vcr("BODY"' in menu and 'Vcr("CAMERA"' in menu
print(f'PASS R001: {len(tabs)} tabs, {len(groups)} group declarations, {len(mapping)} exact RU/EN UI sources; bounded menu-only hook/static scope')
