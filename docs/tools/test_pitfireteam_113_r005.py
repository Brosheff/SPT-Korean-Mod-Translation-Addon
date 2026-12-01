#!/usr/bin/env python3
"""R005 source-backed contract audit. Never substitutes for C# compilation or a game run."""
from pathlib import Path
import argparse, json, zipfile, re, hashlib

ROOT=Path(__file__).resolve().parents[2]
ORIGINAL_PREFIX='SPT-PitFireTeam-1.1.3/'
TEMPLATE='Cannot add {0} to the raid group without a proper kit.'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--previous',type=Path,required=True)
    args=parser.parse_args()
    with zipfile.ZipFile(args.original) as source:
        client=source.read(ORIGINAL_PREFIX+'client/Components/SquadControlMenuUi.Backend.cs').decode('utf-8-sig')
        toaster=source.read(ORIGINAL_PREFIX+'client/Modules/AddTeammateCreationFlow.cs').decode('utf-8-sig')
        server=source.read(ORIGINAL_PREFIX+'server/Services/FriendlyTeammateService.cs').decode('utf-8-sig')
        assert 'string message = $"Cannot add {entry.Nickname} to the raid group without a proper kit.";' in client
        assert 'AddTeammateCreationFlow.ShowToast(message);' in client
        assert 'if (!entry.HasProperRaidKit && !entry.IsWounded)' in client
        assert 'internal static void ShowToast(string message)' in toaster
        assert 'DisplayMessageNotification(' in toaster
        assert 'rejectionReason = $"Cannot add {GetTeammateDisplayName(preparedTeammate)} to the raid group without a proper kit.";' in server
    profile=json.loads((ROOT/'translations/PIT Fireteam.json').read_text(encoding='utf-8-sig'))
    assert profile['mod_version']=='1.1.3' and profile['mod_id']=='pitfireteam.trader.locale'
    new=profile['channels']['small_ui']
    assert len(new)==1 and new[0]['match_mode']=='exact' and new[0]['source']==TEMPLATE
    assert new[0]['id']=='pit.ui.group-invite.missing-kit'
    matching=[row for row in profile['channels']['server_messages'] if row['source']==TEMPLATE]
    assert len(matching)==1 and matching[0]['match_mode']=='template'
    assert new[0]['translation']==matching[0]['translation']
    assert new[0]['translation'].count('{0}')==1 and new[0]['source'].count('{0}')==1
    hook=(ROOT/'src/PitFireTeamToastHooks.cs').read_text(encoding='utf-8')
    plugin=(ROOT/'src/Plugin.cs').read_text(encoding='utf-8-sig')
    for token in ('AssemblyName = "pitFireTeam"', 'Owner = "pitTeam.Modules.AddTeammateCreationFlow"',
                  'ProfileId = "pitfireteam.trader.locale"','Channel = "small_ui"',
                  'GetMethod("ShowToast"', 'new[] { typeof(string) }',
                  'method.IsStatic', 'method.ReturnType != typeof(void)',
                  'nameof(BeforeShowToast)', 'private static void BeforeShowToast(ref string __0)',
                  '__0.StartsWith(Prefix, StringComparison.Ordinal)',
                  '__0.EndsWith(Suffix, StringComparison.Ordinal)',
                  'LocaleMode.IsKoreanCulture(culture)', 'data.Translate(ProfileId, Channel, SourceTemplate, culture)',
                  'string.Format(CultureInfo.InvariantCulture, localized, name)', 'profiles = null;'):
        assert token in hook, token
    assert 'return false;' not in hook
    assert 'private const string Prefix = "Cannot add ";' in hook
    assert 'private const string Suffix = " to the raid group without a proper kit.";' in hook
    assert f'private const string SourceTemplate = "{TEMPLATE}";' in hook
    assert hook.count('harmony.Patch(')==1
    assert plugin.count('PitFireTeamToastHooks.Enable(')==2
    assert plugin.count('PitFireTeamToastHooks.Disable()')>=3
    assert 'pitFireTeamToastPending = count == 0;' in plugin
    assert 'pitFireTeamToastHarmony?.UnpatchSelf();' in plugin
    # Verify R004 entire protected code/data state: only this original profile and Plugin.cs may change;
    # the only new protected file must be the scoped client toast implementation.
    with zipfile.ZipFile(args.previous) as prev:
        protected=('src/','server-src/','translations/','config-ui/','native-locales/','build/')
        before={info.filename:hashlib.sha256(prev.read(info.filename)).hexdigest()
                for info in prev.infolist() if info.filename.startswith(protected) and not info.is_dir()}
        after={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
               for folder in protected for p in (ROOT/folder).rglob('*') if p.is_file()
               and '__pycache__' not in p.parts and p.suffix!='.pyc'}
        actual={key for key in before.keys() | after.keys() if before.get(key)!=after.get(key)}
        assert actual=={'src/Plugin.cs','src/PitFireTeamToastHooks.cs','translations/PIT Fireteam.json'}, actual
    quest=json.loads((ROOT/'translations/PIT Fireteam Going Rogue.json').read_text(encoding='utf-8-sig'))
    assert quest['mod_version']=='1.0.1' and len(quest['channels']['locale'])==50
    print('PASS R005: client missing-kit output -> scoped toast string -> editable small_ui exact rule; server template identical; late bind/unpatch; R004 source preserved (3 protected paths changed).')
    print('NOT TESTED: .NET compilation, Harmony runtime, real notification/game UI or locale switch, Razor web editor.')


if __name__=='__main__':main()
