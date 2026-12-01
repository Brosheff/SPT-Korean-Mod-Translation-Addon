"""R007 original-driven scoped client TMP-font coverage regression.

Verifies source-method signatures, bounded Harmony patch installation, and R006
protected-file preservation. This is not a C# compilation or game/UI test.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
PFX='SPT-PitFireTeam-1.1.3/'


def sha(raw): return hashlib.sha256(raw).hexdigest()


def method_signature(source: str, name: str, return_type: str, count: int) -> bool:
    pattern=r'\b'+re.escape(return_type)+r'\s+'+re.escape(name)+r'\s*\(([^)]*)\)'
    matches=re.findall(pattern,source,re.S)
    return any(len([x for x in value.split(',') if x.strip()])==count for value in matches)


def run(previous:Path, original:Path):
    with zipfile.ZipFile(previous) as old, zipfile.ZipFile(original) as orig:
        assert old.read('src/Plugin.cs')==(ROOT/'src/Plugin.cs').read_bytes(), 'Plugin registration modified unexpectedly'
        previous_runtime={p:sha(old.read(p)) for p in old.namelist() if p.startswith(('src/','server-src/','translations/','config-ui/','native-locales/','contract-locales/','build/')) and not p.endswith('/')}
        current_runtime={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for folder in ('src','server-src','translations','config-ui','native-locales','contract-locales','build') for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
        delta={p for p in previous_runtime.keys()|current_runtime.keys() if previous_runtime.get(p)!=current_runtime.get(p)}
        assert delta == {'src/PitFireTeamButtonFontHooks.cs'},delta

        profile=(orig.read(PFX+'client/Patches/OtherPlayerProfileScreenPatch.LoadoutUi.cs')+orig.read(PFX+'client/Patches/OtherPlayerProfileScreenPatch.cs')+orig.read(PFX+'client/Patches/OtherPlayerProfileScreenPatch.RenameUi.cs')).decode('utf-8-sig')
        builds=orig.read(PFX+'client/Patches/TeammateEquipmentBuildsScreenPatch.cs').decode('utf-8-sig')
        assert method_signature(profile,'CreateOverlayText','CustomTextMeshProUGUI',8)
        assert method_signature(profile,'CreateAggressionLabel','CustomTextMeshProUGUI',10)
        assert method_signature(profile,'ShowRenameOverlay','void',2)
        assert 'public static GameObject RenameOverlayRoot { get; set; }' in profile
        assert 'RenameOverlayRoot = overlayRoot;' in profile
        assert 'CloseRenameOverlay();' in profile
        assert 'label.text = text;' in profile
        assert method_signature(builds,'CreateOverlayText','GameObject',4)
        assert 'textObject.GetComponent<TextMeshProUGUI>()' in builds
        assert 'label.text = text;' in builds

        hook=(ROOT/'src/PitFireTeamButtonFontHooks.cs').read_text()
        assert 'Assembly pitAssembly = null;' in hook and 'pitAssembly = assembly;' in hook
        assert 'var profile = pitAssembly.GetType("pitTeam.Patches.OtherPlayerProfileScreenPatch", false)' in hook
        assert 'var builds = pitAssembly.GetType("pitTeam.Patches.TeammateEquipmentBuildsScreenFlow", false)' in hook
        for name,arity,callback in [('CreateOverlayText',8,'AfterProfileOverlayText'),('CreateAggressionLabel',10,'AfterProfileOverlayText'),('ShowRenameOverlay',2,'AfterShowRenameOverlay')]:
            assert f'PatchOptional(harmony, profile, "{name}", {arity}, nameof({callback}))' in hook
        assert 'PatchOptional(harmony, builds, "CreateOverlayText", 4, nameof(AfterBuildOverlayText))' in hook
        for name in ('AfterProfileOverlayText','AfterBuildOverlayText','AfterShowRenameOverlay'):
            assert f'private static void {name}(' in hook
        assert 'root.GetComponentsInChildren<TMP_Text>(true)' in hook and 'pitFireTeam_RenameOverlay' in hook
        assert 'renameOverlayRootProperty = null;' in hook
        assert 'Canvas.preWillRenderCanvases -= BeforeCanvasRender;' in hook
        assert 'if (!korean) Restore(label, state);' in hook
        assert 'else if (label.isActiveAndEnabled) EnsureKoreanGlyphs(label, state);' in hook
        assert 'label.font = font;' in hook and 'label.fontSharedMaterial = material;' in hook
        assert 'if (!HasHangul(text))' in hook and 'HasAllGlyphs(' in hook
        assert 'typeof(TMP_Text)' not in hook or 'harmony.Patch(AccessTools.PropertySetter(typeof(TMP_Text)' not in hook
        assert 'new Harmony(' not in hook, 'new owner must not be introduced'
        assert 'PitFireTeamButtonFontHooks.Enable(' in (ROOT/'src/Plugin.cs').read_text()
        assert 'PitFireTeamButtonFontHooks.Disable()' in (ROOT/'src/Plugin.cs').read_text()

    old_manifest=json.loads((ROOT/'docs/records/work-history/20261124_PitFireTeam_113_R006/handoff.json').read_text())
    current_manifest=json.loads((ROOT/'docs/records/work-history/20261124_PitFireTeam_113_R007/handoff.json').read_text())
    assert old_manifest['source_digest']==current_manifest['source_digest']
    assert old_manifest['round']==6 and current_manifest['round']==7
    assert old_manifest['targets']==current_manifest['targets'], 'No false closure of unreviewed original candidates'
    assert old_manifest['file_reviews']==current_manifest['file_reviews'], 'No blanket file review'
    print('PASS R007: four original-confirmed scoped TMP entry paths, language/restore/unpatch invariants and R006 protected-file preservation; unresolved original candidates retained')
    print('NOT RUN: C# compilation, Harmony patch install, Unity canvas rendering, editor web localization, real-game action regression')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--previous',type=Path,required=True)
    ap.add_argument('--original',type=Path,required=True)
    args=ap.parse_args()
    try:run(args.previous,args.original)
    except Exception as e:
        print('FAIL R007:',type(e).__name__,str(e),file=sys.stderr)
        sys.exit(1)
