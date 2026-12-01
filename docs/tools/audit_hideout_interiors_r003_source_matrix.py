"""Hideout Interiors R003 independently reconstructed upstream output matrix.
This is a static simulation of source strings, *not* compiled C# or in-game execution.
"""
import csv,json,re,sys
from pathlib import Path
root=Path(sys.argv[1])
out=Path(sys.argv[2])
with (root/'translations/Hideout Interiors.json').open(encoding='utf-8') as f:doc=json.load(f)
source=(root/'docs/reference-data/HideoutInteriors-0.1.0/HideoutInteriors-main.zip')
assert source.exists()
import zipfile
with zipfile.ZipFile(source) as z:
 cat=z.read('HideoutInteriors-main/Client/Interiors.Catalog.cs').decode('utf-8-sig')
 dec=z.read('HideoutInteriors-main/Client/Interiors.Decor.cs').decode('utf-8-sig')
assert all(s in cat for s in ['private static void Status()', '" THINGS"','private static void ResetClicked()','private static void RefreshHiddenTab()', 'private static void DecorButton()'])
assert all(s in dec for s in ['private static void DecorTip(Transform t)', 'private static void DecorTick()', 'DisplayMessageNotification('])
# The matrix must not pass on JSON translation alone: confirm that the actual
# addon hook still applies its guarded upstream collection count correction.
hook=(root/'src/HideoutInteriorsUiHooks.cs').read_text(encoding='utf-8')
assert all(x in hook for x in (
    'private static string TranslateAggregateStatusHead(',
    'var field = moving ? carryingField : selectionField;',
    'var collection = field?.GetValue(null) as ICollection;',
    'collection.Count',
    'string.Equals(source, countText + " THINGS", StringComparison.Ordinal)',
    'korean = aggregateContext ? TranslateAggregateStatusHead(objectName, moving)',
    'selectionField = selectedField; carryingField = carriedField;',
)), 'R003 guarded aggregate status hook missing or no longer connected'
P=re.compile(r'\{([A-Za-z_][A-Za-z0-9_]*|[0-9]+)\}')
def translate(rows,value):
    """Minimal port of TextRules rule order; never a substitute for executing it."""
    for row in rows:
        src,tr,mode=row['source'],row['translation'],row['match_mode']
        if mode=='exact' and value==src:value=tr
        elif mode=='segment' and src in value:value=value.replace(src,tr)
        elif mode=='template':
            parts=[];last=0;names=[]
            for m in P.finditer(src):
                parts.extend((re.escape(src[last:m.start()]),'([\\s\\S]+?)'))
                names.append(m.group(1));last=m.end()
            parts.append(re.escape(src[last:]))
            mt=re.fullmatch(''.join(parts),value)
            if mt:
                values=dict(zip(names,mt.groups()))
                value=P.sub(lambda x:values[x.group(1)],tr)
    return value

def apply_status_hook(upstream,translated,count):
    """Static model of the *separate* read-only Postfix, not executed C#."""
    if count is None or count == 1: return translated
    match=re.match(r'^<b>(MOVING )?(\d+ THINGS)</b> · ', upstream)
    if not match: return translated
    moving=bool(match.group(1))
    suffix=upstream[match.end()-3:]
    if moving and not suffix.startswith(' · belongs to '):return translated
    if not moving and not suffix.startswith((' · turning about ',' · at ',' · along ')):return translated
    what=match.group(2)
    if what != str(count)+' THINGS': return translated
    old='<b>'+what+(' 이동 중' if moving else '</b>')
    new='<b>물건 '+str(count)+'개'+(' 이동 중' if moving else '</b>')
    return new+translated[len(old):] if translated.startswith(old) else translated

cases=[]
def check(group,branch,src,expect=(),must_not=(),note='',aggregate_count=None):
    cases.append((group,branch,src,expect,must_not,note,aggregate_count))
name='BOX_01';multi='3 THINGS';owner='decoration, new'; area='Generator';p='(1, 2, 3)';key='G'
moving='<b>MOVING {what}</b> · belongs to {belong}\nLet go to put down · R: turn (Shift+R: 15°) · T: change whom it belongs to · Right-click: cancel'
check('Status','dragging/normal',moving.format(what=multi,belong='no area: stays put'),('이동 중','물건 3개','소속 구역 없음'),('THINGS',),aggregate_count=3)
check('Status','dragging/newCopy',moving.format(what=multi,belong="the area it's put in")+' · let go over the panel: put back',('이동 중','물건 3개','되돌리기'),('THINGS',),aggregate_count=3)
check('Status','axis/turn/drag',f'<b>{multi}</b> · turning about X +15°\nLet go to put down · Ctrl: 15° steps · Right-click: cancel',('회전 중','물건 3개','X축'),('THINGS',),aggregate_count=3)
check('Status','axis/turn/hover',f'<b>{multi}</b> · at {p}\nDrag the X ring to turn about X (Ctrl: 15° steps) · {key}: move arrows',('회전 고리','물건 3개',p),('THINGS',),aggregate_count=3)
check('Status','axis/move/drag',f'<b>{multi}</b> · along X +0.05 m · at {p}\nLet go to put down · Ctrl: 5 cm steps · Right-click: cancel',('축 방향','물건 3개','+0.05',p),('THINGS',),aggregate_count=3)
check('Status','axis/move/hover',f'<b>{multi}</b> · at {p}\nDrag the X arrow to move along X only (Ctrl: 5 cm steps) · {key}: turn rings',('회전 고리','물건 3개',p),('THINGS',),aggregate_count=3)
check('Status','area icon / single',f'<b>{area}</b>\nClick: the {name} belongs to {area} from now on (outlined with it, moving with it)',('소속 구역',name,area),())
check('Status','area icon / multiple',f'<b>{area}</b>\nClick: the 3 selected things belong to {area} from now on (outlined with it, moving with it)',('선택한 물건 3개',area),())
check('Status','area icon / empty',f'<b>{area}</b>\nSelect things first, then click this icon to give them to {area}',('먼저 물건',area),())
for single in (False,True):
 for giz in ('turn rings','move arrows'):
  for act in ('remove','hide'):
   decor='decoration, new' if act=='remove' else 'the area it belongs to now'
   head=f'<b>{name}</b> · {decor}' if single else '<b>3 SELECTED</b>'
   src=f"{head}\nDrag to move · R: turn · {key}: {giz} · T: puts down in no area: stays put · Click an area's icon: give to it · Delete: {act} · Backspace: the game's spot · Esc: done"
   check('Status',f'selected/{"single" if single else "multiple"}/{giz}/{act}',src,('이동',('제거' if act=='remove' else '숨기기'),('BOX_01' if single else '3개 선택됨')),())
check('Status','hover thing',f'<b>{name}</b> · {owner}\nClick to select · Shift+click to add · drag on the floor to box-select · Esc: done',('선택',name,'장식품'),())
check('Status','idle','<b>DECOR MODE</b> · what you put down belongs to no area: stays put (T to change)\nPoint at a thing to outline it · click to select · drag on the floor to box-select · drag from the panel to add · Esc: done',('꾸미기 모드','소속 구역 없음'),())
check('DecorTip','unselected',f'<b>{name}</b> · {owner}\n<size=13>Click to select · Shift+click to add</size>',('선택',name,'<size=13>'),())
check('DecorTip','selected',f'<b>{name}</b> · {owner}\n<size=13>Drag to move · arrows to move exactly</size>',('이동',name,'<size=13>'),())
check('resetLabel','first click','CLICK AGAIN',('다시 클릭',),())
check('resetLabel','confirm/timeout','RESET ALL',('전체 초기화',),())
check('hidden tab','count','Hidden (3)',('숨긴 물건 (3)',),())
check('overview tooltip','delegate','Decorate the hideout',('은신처 꾸미기',),())
check('notification','reset all','The hideout is as the game has it: 3 thing(s) back, 2 decoration(s) gone.',('3개','2개','복원'),())
check('notification','no selection',"Select things first, then click an area's icon to give them to it.",('먼저 물건',),())
check('notification','copy error',"BOX_01 couldn't be copied.",('BOX_01','복제하지 못했습니다'),())
check('notification','area single',f'BOX_01 belongs to {area} now.',('BOX_01',area,'소속 구역'),())
check('notification','area multi',f'3 things belong to {area} now.',('3개',area,'소속 구역'),())

rows=[];failure=0
for grp,branch,src,expect,must_not,note,aggregate_count in cases:
    kind='notifications' if grp=='notification' else 'small_ui'
    tr=translate(doc['channels'][kind],src)
    if grp=='Status':tr=apply_status_hook(src,tr,aggregate_count)
    missing=[s for s in expect if s not in tr];remaining=[s for s in must_not if s in tr]
    status='FAIL' if missing or remaining or src==tr else 'PASS'
    failure+=status=='FAIL'
    rows.append({'group':grp,'branch':branch,'status':status,'source':src,'simulated_korean':tr,'missing_expected':' | '.join(missing),'untranslated_fragments':' | '.join(remaining),'note':note,'aggregate_count':str(aggregate_count) if aggregate_count is not None else ''})
with out.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print('SOURCE_RECONSTRUCTION:',len(rows),'cases; PASS',len(rows)-failure,'FAIL',failure,'(not executed C#)')
for x in rows:
 if x['status']=='FAIL':print('FAIL:',x['group'],x['branch'],'=>',x['simulated_korean'].splitlines()[0])
# Deliberate counterexamples: an upstream item really named "3 THINGS" in a
# one-item selection must not become "물건 3개". Unrelated/mismatched counts too.
for branch,source,count in [
    ('single-object-named-3-THINGS',moving.format(what=multi,belong='no area: stays put'),1),
    ('stale-count',moving.format(what=multi,belong='no area: stays put'),2),
    ('unrelated-label','<b>3 THINGS</b> · random status',3),
]:
    korean=translate(doc['channels']['small_ui'],source)
    observed=apply_status_hook(source,korean,count)
    if '물건 3개' in observed:
        print('FAIL: negative counterexample',branch,observed.splitlines()[0])
        failure+=1
print('R003_NEGATIVE_COUNTEREXAMPLES:',3,'checked', '(static Postfix model only)')
# A failed source-aligned matrix is a failed audit, not a pass.
raise SystemExit(1 if failure else 0)
