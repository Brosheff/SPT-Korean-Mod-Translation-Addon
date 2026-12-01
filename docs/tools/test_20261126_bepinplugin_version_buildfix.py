#!/usr/bin/env python3
"""Client net48 compile-failure regression: BepInPlugin.Version is System.Version.

Static source and build-preflight checks only: actual dotnet compilation must
be performed separately and is not claimed by this tool.
"""

from hashlib import sha256
from pathlib import Path
import importlib.util
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / 'build/verify_release.py'
ORIGINAL = {
    'src/BodyCameraMenuHooks.cs': '8e219f4b636a8ecb97a7efa4c8824e2759eb41738791e1cd12060925b5685d53',
    'src/HawksRonShieldsUiHooks.cs': '90c2e9bad26e5704064d1cc4471a5b4963409280c5509c32d672b6259d5dac9e',
    'src/ImprovedTabUiHooks.cs': '6a95549ccff0b343a58d8b725c30fc7a86f47f5b5886af70dd920a843b55fd23',
    'src/StanceOverhaulWheelHooks.cs': '6073f01a2890a4fe6e1f560646d33662d71e9eda70659021089a3f0590fcf036',
}
OLD = '!string.Equals(metadata.Version, PluginVersion, StringComparison.Ordinal)'
FIXED = '!string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)'


def main():
    sys.path.insert(0, str(BUILD.parent))
    spec = importlib.util.spec_from_file_location('spt_build_preflight', BUILD)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    assert not module.check_bepinplugin_version_equals(ROOT), 'build preflight reports fixed source'
    for rel, old_sha in ORIGINAL.items():
        path = ROOT / rel
        raw = path.read_bytes()
        # The original R006 code had precisely one untyped version comparison.
        assert raw.count(FIXED.encode()) == 1, f'expected one fixed version comparison: {rel}'
        assert OLD.encode() not in raw, f'old CS1503 source returned: {rel}'
        # Undo only the fix to prove that all the rest of the hook is unchanged.
        original = raw.replace(FIXED.encode(), OLD.encode())
        assert sha256(original).hexdigest() == old_sha, f'unrelated hook code changed: {rel}'
        assert b'!string.Equals(metadata.GUID, PluginGuid, StringComparison.Ordinal)' in raw
        assert b'GetCustomAttributes(typeof(BepInPlugin), false)' in raw

        # Negative regression: changing any one hook back to the CS1503 source
        # must make the build-owned preflight fail.
        with tempfile.TemporaryDirectory(prefix='spt-bepin-version-') as tmp:
            test = Path(tmp) / rel
            test.parent.mkdir(parents=True)
            test.write_bytes(original)
            problems = module.check_bepinplugin_version_equals(Path(tmp))
            assert len(problems) == 1 and rel in problems[0], f'missed CS1503 source: {rel}'
            # Reverse-argument ordering is the same invalid overload.
            test.write_bytes(raw.replace(FIXED.encode(),
                b'!string.Equals(PluginVersion, metadata.Version, StringComparison.Ordinal)'))
            problems = module.check_bepinplugin_version_equals(Path(tmp))
            assert len(problems) == 1 and rel in problems[0], f'missed reverse CS1503 source: {rel}'
    # Check first-argument only so a differently named version variable is not
    # accidentally assumed to be a BepInPlugin attribute.
    print('PASS: four version guards are typed correctly and preserve all other R006 hook bytes')
    print('PASS: build preflight detects each independently reintroduced CS1503 call')
    print('LIMIT: net48 compilation / game display have not been executed by this test')


if __name__ == '__main__':
    main()
