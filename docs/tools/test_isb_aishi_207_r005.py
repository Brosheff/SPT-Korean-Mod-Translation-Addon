#!/usr/bin/env python3
"""R005 static source/output contract for ISB Aishi 2.0.7.

Checks limited to source/JSON/Harmony *source*; this does not execute Unity,
Harmony IL transpilation or the compiled AishiKeysV2 assembly.
"""
import copy
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

SOURCE = {
    'aishi.anomaly.menu.reveal_properties': ('Reveal Properties', '속성 밝혀내기'),
    'aishi.anomaly.error.session_not_ready': ('The inventory session is not ready. Try again.', '인벤토리 세션이 준비되지 않았습니다. 다시 시도해 주세요.'),
    'aishi.anomaly.error.equip_analyser': ('Equip the analyser in a special slot.', '분석기를 특수 슬롯에 장착해 주세요.'),
    'aishi.anomaly.error.no_charges': ('The analyser has no charges remaining.', '분석기의 남은 충전 횟수가 없습니다.'),
    'aishi.anomaly.error.server_rejected': ('The server rejected the analysis.', '서버에서 분석 요청을 거부했습니다.'),
    'aishi.anomaly.error.invalid_response': ('Invalid analysis response.', '올바르지 않은 분석 응답입니다.'),
    'aishi.anomaly.error.invalid_anomaly': ('Invalid anomaly.', '올바르지 않은 이상현상 아이템입니다.'),
    'aishi.anomaly.error.invalid_charges': ('Invalid analyser charges.', '분석기의 충전 횟수가 올바르지 않습니다.'),
    'aishi.anomaly.error.inventory_unavailable': ('The active inventory is unavailable.', '현재 인벤토리를 사용할 수 없습니다.'),
    'aishi.anomaly.error.profile_changed': ('The active profile changed. Try again.', '사용 중인 프로필이 변경되었습니다. 다시 시도해 주세요.'),
    'aishi.anomaly.error.anomaly_missing': ('The anomaly is no longer in your inventory.', '해당 이상현상 아이템이 더 이상 인벤토리에 없습니다.'),
    'aishi.anomaly.error.save_failed': ('Profile saving failed; analysis was not charged.', '프로필을 저장하지 못했으며 분석기 충전 횟수는 차감되지 않았습니다.'),
}

def check(now, old, code, client, server, insurance):
    assert now['mod_version'] == '2.0.7'
    assert now['mod_id'] == 'com.samc137.aishi'
    old_rows=old['channels']['small_ui']; rows=now['channels']['small_ui']
    assert len(rows)==len(old_rows)+12==322, 'R004 rows changed or R005 missing'
    assert rows[:len(old_rows)]==old_rows, 'R001-R004 UI regressions'
    assert now['channels']['locale']==old['channels']['locale']
    assert now['channels']['locale_source_fallback']==old['channels']['locale_source_fallback']
    assert len({r['id'] for r in rows})==len(rows), 'duplicate IDs'
    assert len({r['source'] for r in rows if r.get('match_mode')=='exact'})==len([r for r in rows if r.get('match_mode')=='exact']), 'duplicate exact source'
    assert set(r['id'] for r in rows[-12:])==set(SOURCE)
    for row in rows[-12:]:
        en,ko=SOURCE[row['id']]
        assert row=={'id':row['id'],'source':en,'translation':ko,'match_mode':'exact'},row['id']
    original_locale=[r for r in now['channels']['locale'] if r.get('key')=='Aishi/RevealProperties']
    assert len(original_locale)==1 and original_locale[0]['source']=='Reveal Properties' and original_locale[0]['translation']=='속성 밝혀내기'
    assert 'class AishiRevealPropertiesMenu' in client
    assert '__result.method_2("aishi_reveal_properties", "Reveal Properties", () => AnomalyRevealClient.Reveal(item), null)' in client
    assert 'AnomalyRevealClient.CanReveal(item)' in client
    assert 'internal static async void Reveal(Item item)' in client
    assert 'NotificationManagerClass.DisplayWarningNotification("aishi_anomaly_revealed".Localized())' in client
    assert 'NotificationManagerClass.DisplayWarningNotification(error.Message)' in client
    assert 'reply?.error ?? "The server rejected the analysis."' in client
    # Independent source-led inventory, not derived from profile rule count:
    # client fixed exceptions plus the server's serialised Failure(error) strings.
    reveal_body=client.split('internal static async void Reveal(Item item)',1)[1].split('[HarmonyPatch',1)[0]
    client_errors=set(re.findall(r'new InvalidOperationException\("([^"]+)"\)',reveal_body))
    client_errors.update(re.findall(r'\?\? "([^"]+)"',reveal_body))
    server_errors=set(re.findall(r'\bFailure\("([^"]+)"\)',server))
    expected_errors={x[0] for k,x in SOURCE.items() if k!='aishi.anomaly.menu.reveal_properties'}
    assert len(client_errors)==5 and len(server_errors)==8, (client_errors, server_errors)
    assert client_errors|server_errors == expected_errors, 'Original analysis error source inventory changed'
    assert 'private static string Failure(string error)' in server
    for ident,(en,_) in SOURCE.items():
        if ident=='aishi.anomaly.menu.reveal_properties':continue
        assert '"'+en+'"' in (client if ident in {
            'aishi.anomaly.error.session_not_ready',
            'aishi.anomaly.error.server_rejected',
            'aishi.anomaly.error.invalid_response',
        } else client+'\n'+server),ident
        assert code.count('"'+en+'"')==1,('source literal missing/duplicate',ident)
    assert 'new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiRevealPropertiesMenu", "Postfix", 2)' in code
    assert 'new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiTapeConversion", "Postfix", 2)' in code
    assert code.count('PatchAishiAnomalyWarning(aishiAssembly)')==1
    assert code.count('PatchAishiAnomalyWarning(assembly)')==1
    assert 'GetCustomAttribute<AsyncStateMachineAttribute>()?.StateMachineType' in code
    assert '!typeof(IAsyncStateMachine).IsAssignableFrom(stateMachine)' in code
    assert 'moveNextCandidates.Length != 1' in code
    assert '!PatchedMethods.Add(moveNext)' in code
    assert 'codes.Count(IsAishiWarningCall) != 2' in code
    assert 'method.DeclaringType?.FullName != "EFT.Communications.NotificationManager"' in code
    assert 'parameters.Length == 1 && parameters[0].ParameterType == typeof(string)' in code
    assert '.MoveLabelsFrom(code).MoveBlocksFrom(code)' in code
    assert 'if (IsAishiWarningCall(code))' in code
    assert 'new CodeInstruction(OpCodes.Call, displayOnly)' in code
    assert '!LocaleMode.IsKoreanMode()' in code
    assert '!AishiAnalysisErrors.Contains(message)' in code
    assert 'profiles.CanTranslate(AishiWardrobeProfileId, Channel, message)' in code
    assert 'return message;' in code
    assert '"aishi_reveal_properties"' not in code, 'Aishi menu ID changed/translated in add-on source'
    assert 'Only Aishi can insure these restricted ISB items.' in insurance
    assert 'Warning { ErrorMessage = "Only Aishi can insure these restricted ISB items." }' in insurance
    assert 'Only Aishi can insure these restricted ISB items.' not in code


def main():
    root=Path(__file__).resolve().parents[2]
    r4=Path('/mnt/data/SPT-Korean-Mod-Translation-Addon-v1.0.7-ISB-Aishi-2.0.7-R004-Source.zip')
    with ZipFile(r4) as z:
        old=json.loads(z.read('translations/ISB Aishi.json'))
        previous_code=z.read('src/SmallUiLiteralHooks.cs').decode('utf-8-sig')
    now=json.loads((root/'translations/ISB Aishi.json').read_text(encoding='utf-8'))
    code=(root/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8-sig')
    source=root/'docs/reference-data/20261129_ISB_Aishi_207_R005'
    client=(source/'AishiKeysV2/AishiKeys/AnomalyRevealClient.cs').read_text(encoding='utf-8-sig')
    server=(source/'AishiAnomalyReveal.cs').read_text(encoding='utf-8-sig')
    insurance=(source/'AishiDollarServices.cs').read_text(encoding='utf-8-sig')
    check(now,old,code,client,server,insurance)
    assert previous_code in code or all(x in code for x in [
        'PatchAishiPlaylistErrorLabel', 'AfterAishiPlaylistErrorLabel',
        'PatchAishiTapeOptions', 'PatchAishiWardrobeLabels', 'AfterAishiWardrobeRefresh']), 'prior hooks missing'
    for relative in ['src/SmallUiLiteralHooks.cs','translations/ISB Aishi.json']:
        assert len(old['channels']['small_ui'])==310
    for file in [source/'AishiKeysV2/AishiKeys/AnomalyRevealClient.cs',source/'AishiAnomalyReveal.cs',source/'AishiDollarServices.cs']:
        assert file.is_file()
    # Deliberate error injections: every corrupted independent guard must fail.
    mutations=[]
    def modify(which, callback):
        v=[copy.deepcopy(now),old,code,client,server,insurance]
        callback(v)
        mutations.append((which,v))
    modify('menu translation',lambda v:v[0]['channels']['small_ui'][-12].update(translation='손상'))
    modify('error source',lambda v:v[0]['channels']['small_ui'][-1].update(source='wrong'))
    modify('original locale',lambda v:v[0]['channels']['locale'][2017].update(translation='변경'))
    modify('existing row',lambda v:v[0]['channels']['small_ui'][0].update(source='broken'))
    modify('menu action ID',lambda v:v.__setitem__(3,v[3].replace('aishi_reveal_properties','changed_id')))
    modify('server error original',lambda v:v.__setitem__(4,v[4].replace('Invalid anomaly.','Invalid_anomaly.')))
    modify('missing startup hook',lambda v:v.__setitem__(2,v[2].replace('PatchAishiAnomalyWarning(aishiAssembly)','REMOVED')))
    modify('missing late hook',lambda v:v.__setitem__(2,v[2].replace('PatchAishiAnomalyWarning(assembly)','REMOVED')))
    modify('global notification method scope',lambda v:v.__setitem__(2,v[2].replace('method.DeclaringType?.FullName != "EFT.Communications.NotificationManager"','false')))
    modify('missing async IL count guard',lambda v:v.__setitem__(2,v[2].replace('codes.Count(IsAishiWarningCall) != 2','false')))
    modify('missing language guard',lambda v:v.__setitem__(2,v[2].replace('!LocaleMode.IsKoreanMode()','true')))
    modify('server insurance changed',lambda v:v.__setitem__(5,v[5].replace('Only Aishi can insure these restricted ISB items.','REPLACED')))
    for name,values in mutations:
        try:check(*values)
        except AssertionError: pass
        else:raise AssertionError('undetected mutation: '+name)
    print('PASS: R005 12 new source-verified UI/error rows; R001-R004 preserved; 12 negative mutations detected')
    print('LIMIT: static test only; original compiled state-machine IL, SPT Harmony/game remain unverified')

if __name__=='__main__':main()
