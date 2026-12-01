"""R007: independent source-to-profile odds evaluation audit for GamblerTrader 2.0.1.

This reads the supplied original source (or the byte-matched reference mirror),
reimplements the *specified* DescEvaluation algorithm and models the compiled
odds-only adapter. It does NOT run C#, SPT, CustomItemService or a game client.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

import json5

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'docs/reference-data/SPT-GamblerTrader-2.0.1'
PROFILE = ROOT / 'translations/SPT-GamblerTrader.json'
R001 = ROOT / 'docs/records/work-history/SPT-GamblerTrader-2.0.1/R001/R001-OddsAudit.json'
EXPECTED_NUMERIC = re.compile(r'\A(?P<label>.+? - )(?P<value>[+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)(?P<unit>%?)\Z')
ODDS_TOKEN = re.compile(r'\{([^{}]+)\}')


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def float_text(value, decimal=','):
    """Basic .NET-friendly numeric reconstruction for provided finite odds.

    Note: C# Double.ToString uses the server CurrentCulture; both dot and comma
    decimal cases are separately modeled, not claimed to be exact runtime bytes.
    """
    s = format(float(value), '.15g')
    if decimal == ',':
        s = s.replace('.', ',')
    return s


def evaluate(template: str, odds_levels: list, progressive: bool, decimal='.'):
    """Model original LootBoxInfo.DescEvaluation per-token level cycling."""
    offsets = {}
    replacements = []
    result = []
    i = 0
    while i < len(template):
        if template[i] != '{':
            result.append(template[i]); i += 1; continue
        end = template.find('}', i)
        if end < 0:
            result.append(template[i]); i += 1; continue
        key = template[i+1:end]
        level_index = offsets.get(key, 0)
        if level_index >= len(odds_levels) or key not in odds_levels[level_index] or odds_levels[level_index][key] is None:
            result.append('{' + key + '}'); i = end + 1; continue
        current = float_text(odds_levels[level_index][key], decimal)
        result.append(current)
        replacements.append({'key':key,'level':level_index+1,'numeric':current})
        if progressive:
            offsets[key] = (level_index + 1) % len(odds_levels)
        i = end + 1
    return ''.join(result), replacements


def render(source, incoming, korean):
    """Static representation of GamblerTraderOddsLocale.TryRender."""
    if any(x is None for x in (source, incoming, korean)): return None
    s = re.split(r'\r\n|\n', source)
    e = re.split(r'\r\n|\n', incoming)
    t = re.split(r'\r\n|\n', korean)
    if not (len(s)==len(e)==len(t)): return None
    out=[]; count=0
    for a,b,c in zip(s,e,t):
        am = EXPECTED_NUMERIC.fullmatch(a)
        if not am:
            if a!=b:return None
            out.append(c);continue
        bm = EXPECTED_NUMERIC.fullmatch(b)
        tm = EXPECTED_NUMERIC.fullmatch(c)
        if not bm or not tm or am['label']!=bm['label'] or am['unit']!=bm['unit'] or am['unit']!=tm['unit']:
            return None
        out.append(tm['label']+bm['value']+bm['unit']); count+=1
    return '\n'.join(out) if count else None


def main(original_dir: Path, report: Path | None):
    source_file = original_dir / 'lootbox-data/LootBoxInfo.json'
    config_file = original_dir / 'config/config.jsonc'
    assert source_file.is_file() and config_file.is_file(), 'Original source not found'
    # Prevent a stale or modified reference snapshot from hiding a source change.
    for f in [source_file,config_file]:
        mirrored = REF / f.relative_to(original_dir)
        assert mirrored.read_bytes()==f.read_bytes(), 'Reference is not identical to provided source: '+str(f)
    data = json.loads(source_file.read_text(encoding='utf8'))['Items']
    config = json5.loads(config_file.read_text(encoding='utf8'))['Items']
    rows = json.loads(PROFILE.read_text(encoding='utf8'))['channels']['locale']
    expected = json.loads(R001.read_text(encoding='utf8'))['items']
    assert len(data)==129 and len(rows)==392 and len(expected)==129
    assert len({r['key'] for r in rows})==392
    assert [r['key'] for r in rows[:5]]==[('67b7b52a4767af842e0521d0 '+x) for x in ('FullName','FirstName','Nickname','Location','Description')]
    summary = {'items':0,'active':0,'inactive':0,'dynamic_items':0,'static_items':0,'progressive_items':0,
               'original_placeholders':0,'default_numeric_rows':0,'changed_values_checked':0,
               'non_target_rejections_checked':0,'dot_comma_reconstructed':0}
    records=[]
    for index, (cfgkey, box) in enumerate(data.items()):
        i=index+1
        assert cfgkey in config, (i,cfgkey)
        opt=config[cfgkey]
        triple=rows[5+3*index:8+3*index]
        assert [r['key'] for r in triple]==[box['_id']+' '+suffix for suffix in ('Name','ShortName','Description')]
        assert [r['source'] for r in triple[:2]]==[box['name'],box['shortName']]
        assert [r['display_type'] for r in triple]==['item_name','default','item_description']
        assert all(r.get('match_mode')=='exact' and r.get('seed_missing') is True for r in triple)
        assert all(r.get('source_variants') is None and r.get('source_alternatives') is None for r in triple)
        assert all(r['translation'] and 'translation_bilingual' not in r for r in triple)
        assert box['_id']==expected[index]['id'] and cfgkey==expected[index]['config_key']
        src=box['desc']; ko=triple[2]['translation']; prediction=triple[2]['source']
        odds=opt.get('odds') or []
        calc,actual_occ=evaluate(src, odds, bool(opt.get('progressive')), decimal='.') if odds else (src, [])
        assert calc==prediction==expected[index]['description_after_evaluation_invariant_culture_prediction'], (i,cfgkey,'default source mismatch')
        assert len(actual_occ)==len(ODDS_TOKEN.findall(src)), (i,cfgkey,'unresolved token')
        enlines=prediction.split('\n'); kolines=ko.split('\n')
        assert len(enlines)==len(kolines),(i,cfgkey,'line-count mismatch')
        numeric=[]
        for li,(english,korean) in enumerate(zip(enlines,kolines)):
            em=EXPECTED_NUMERIC.fullmatch(english)
            if em is None:continue
            km=EXPECTED_NUMERIC.fullmatch(korean)
            assert km and em['value']==km['value'] and em['unit']==km['unit'], (i,cfgkey,li,'numeric mismatch')
            numeric.append({'line':li+1,'source_label':em['label'],'korean_label':km['label'],
                            'value':em['value'],'unit':em['unit']})
            # Each row independently tests a dot- and comma-decimal change.
            for changed in ('13.125','13,125'):
                live=enlines.copy();live[li]=em['label']+changed+em['unit']
                output=render(prediction,'\n'.join(live),ko)
                assert output is not None and output.split('\n')[li]==km['label']+changed+em['unit']
                summary['changed_values_checked']+=1
                live[li]='Unrelated outcome - '+changed+em['unit']
                assert render(prediction,'\n'.join(live),ko) is None
                live[li]=em['label']+changed+('' if em['unit']=='%' else '%')
                assert render(prediction,'\n'.join(live),ko) is None
                summary['non_target_rejections_checked']+=2
        assert len(numeric)==len(actual_occ), (i,cfgkey,'template/numeric count')
        summary['original_placeholders']+=len(actual_occ)
        summary['default_numeric_rows']+=len(numeric)
        assert (render(prediction,prediction,ko)==ko)==bool(numeric)
        if numeric:
            summary['dynamic_items']+=1
            assert render(prediction,prediction+'\nExtra line',ko) is None
            if enlines:
                live=enlines.copy();live[0]='Unknown intro instead of the game text'
                assert render(prediction,'\n'.join(live),ko) is None
            # Reconstruct the SERVER's changed-odds path from its actual config
            # structure. Alter every named key in every loyalty tier, then require
            # the adapter to retain all and only the new numeric outcomes.
            changed=copy.deepcopy(odds)
            for loyalty, tier in enumerate(changed):
                for key,val in tier.items():
                    if val is not None: tier[key]=float(loyalty+1)+13.125
            c_dot,changed_positions=evaluate(src,changed,bool(opt.get('progressive')),decimal='.')
            c_comma,_=evaluate(src,changed,bool(opt.get('progressive')),decimal=',')
            assert len(changed_positions)==len(actual_occ)
            for live in [c_dot,c_comma]:
                new_korean=render(prediction,live,ko)
                assert new_korean is not None,(i,cfgkey,'changed odds failed')
                nowlines=new_korean.split('\n'); en_live=live.split('\n')
                for item in numeric:
                    li=item['line']-1
                    match=EXPECTED_NUMERIC.fullmatch(en_live[li]);translated=EXPECTED_NUMERIC.fullmatch(nowlines[li])
                    assert match and translated
                    assert translated['value']==match['value'] and translated['unit']==match['unit']
                    assert translated['label']==item['korean_label']
                for li, english in enumerate(enlines):
                    if not EXPECTED_NUMERIC.fullmatch(english):
                        assert nowlines[li]==kolines[li]
                summary['dot_comma_reconstructed']+=1
        else:
            summary['static_items']+=1
            assert not ODDS_TOKEN.findall(src)
        summary['items']+=1
        summary['active' if opt['enable'] else 'inactive']+=1
        summary['progressive_items']+=bool(opt['progressive'])
        records.append({'index':i,'config_key':cfgkey,'item_id':box['_id'],
                        'enabled_by_default':opt['enable'],'progressive':opt['progressive'],
                        'template_placeholders':len(actual_occ),
                        'default_numeric_rows':len(numeric),
                        'default_english_source_sha256':digest(prediction.encode()),
                        'korean_body_sha256':digest(ko.encode()),
                        'odds_rows':numeric,
                        'key_verified_from_upstream_props_id_only':True,
                        'actual_CustomItemService_locale_keys':'unverified',
                        'actual_SPT_English_locale':'unverified',
                        'actual_SPT_Korean_display':'unverified'})
    assert summary=={'items':129,'active':120,'inactive':9,'dynamic_items':119,'static_items':10,
                     'progressive_items':46,'original_placeholders':785,'default_numeric_rows':785,
                     'changed_values_checked':1570,'non_target_rejections_checked':3140,
                     'dot_comma_reconstructed':238},summary
    audit={'scope':'static source/profile/odds-only algorithm model, not actual C# or SPT execution',
           'original_files':{'LootBoxInfo.json_sha256':digest(source_file.read_bytes()),
                             'config.jsonc_sha256':digest(config_file.read_bytes())},
           'translation_profile_sha256':digest(PROFILE.read_bytes()),
           'summary':summary,'items':records,
           'runtime_unverified':['CustomItemService generated locale keys and en-only language fallback',
                                  'raw kr/kr-en MergeGlobal input and original key visibility',
                                  'actual server CurrentCulture and Double.ToString output',
                                  'client AddonBridge/Harmony execution and item name/mod credit presentation',
                                  'enable state changes in live server and in-game display']}
    if report:
        assert report.resolve().is_relative_to((ROOT/'docs/records').resolve()), 'Report must be under docs/records'
        report.parent.mkdir(parents=True,exist_ok=True)
        report.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('OK: R007',json.dumps(summary,ensure_ascii=False))
    return audit

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,default=REF)
    p.add_argument('--report',type=Path)
    args=p.parse_args()
    main(args.original,args.report)
