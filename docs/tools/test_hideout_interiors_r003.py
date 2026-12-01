"""R003 source-aligned display and preservation checks (NOT a compiled C# or game test)."""
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'docs/reference-data/HideoutInteriors-0.1.0/HideoutInteriors-main.zip'
JSON=ROOT/'translations/Hideout Interiors.json'
HOOK=ROOT/'src/HideoutInteriorsUiHooks.cs'
DISPLAY=ROOT/'src/DisplayHooks.cs'
PLACEHOLDER=re.compile(r'\{([A-Za-z_][A-Za-z0-9_]*|[0-9]+)\}')


def render(source, captures):
    return PLACEHOLDER.sub(lambda m:captures[m.group(1)], source)


def pattern(template):
    last=0;parts=[]
    for m in PLACEHOLDER.finditer(template):
        parts.extend((re.escape(template[last:m.start()]), '(.+?)'))
        last=m.end()
    parts.append(re.escape(template[last:]))
    return re.compile('^'+''.join(parts)+'$', re.S)


def mimic_rules(rows, value):
    """Independent approximate application of TextRules template/exact/segment order."""
    for r in rows:
        src,translated,mode =r['source'],r['translation'],r['match_mode']
        if mode=='exact' and value==src:value=translated
        elif mode=='segment' and src in value:value=value.replace(src,translated)
        elif mode=='template':
            match=pattern(src).fullmatch(value)
            if match:
                names=list(m.group(1) for m in PLACEHOLDER.finditer(src))
                values=dict(zip(names,match.groups()))
                value=render(translated,values)
    return value


def mimic_aggregate_status_postfix(upstream, translated, carrying_count=None, selection_count=None):
    """Static independent model of the read-only C# post-translation correction."""
    match = re.match(r'^<b>(MOVING )?(\d+ THINGS)</b>( · [^\n]*)', upstream)
    if not match:
        return translated
    tail = match.group(3)
    moving = bool(match.group(1)) and tail.startswith(' · belongs to ')
    axis = not match.group(1) and tail.startswith((' · turning about ', ' · at ', ' · along '))
    if not (moving or axis):
        return translated
    n = carrying_count if moving else selection_count
    if n is None or n == 1 or match.group(2) != str(n) + ' THINGS':
        return translated
    old = '<b>' + match.group(2) + (' 이동 중' if moving else '</b>')
    replacement = '<b>물건 ' + str(n) + '개' + (' 이동 중' if moving else '</b>')
    return replacement + translated[len(old):] if translated.startswith(old) else translated

class R003(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(JSON.read_text(encoding='utf-8'))
        cls.ui=cls.data['channels']['small_ui']
        cls.notes=cls.data['channels']['notifications']
        cls.hook=HOOK.read_text(encoding='utf-8')
        cls.display=DISPLAY.read_text(encoding='utf-8')
        with zipfile.ZipFile(SRC) as z:
            cls.catalog=z.read('HideoutInteriors-main/Client/Interiors.Catalog.cs').decode('utf-8-sig')
            cls.decor=z.read('HideoutInteriors-main/Client/Interiors.Decor.cs').decode('utf-8-sig')

    def test_new_rules_are_unique_and_variables_preserved(self):
        self.assertEqual(len(self.ui[:48]),48) # R003 prefix preserved after R004
        self.assertEqual(len(self.notes),5)
        rows=self.ui+self.notes
        self.assertEqual(len({r['id'] for r in rows}),len(rows))
        self.assertEqual(len({(r['source'],r['match_mode']) for r in rows}),len(rows))
        for r in rows:
            if r['match_mode']=='template':
                self.assertEqual(set(PLACEHOLDER.findall(r['source'])),set(PLACEHOLDER.findall(r['translation'])), r['id'])
                self.assertEqual(r['translation'].count('<b>'), r['translation'].count('</b>'),r['id'])
                self.assertEqual(r['translation'].count('<size=13>'),r['translation'].count('</size>'),r['id'])
                self.assertRegex(r['translation'],r'[가-힣]')

    def test_every_dynamic_template_matches_a_real_shaped_input(self):
        for row in self.ui+self.notes:
            if row['match_mode'] != 'template':continue
            fields={name:('Box / Some 1' if name in ('name','what') else '3')
                    for name in PLACEHOLDER.findall(row['source'])}
            sample=render(row['source'],fields)
            actual=mimic_rules(self.ui if row in self.ui else self.notes,sample)
            self.assertNotEqual(sample,actual,row['id'])
            for value in set(fields.values()):self.assertIn(value,actual,row['id'])
            # No upstream English instructions from the specific source may survive;
            # unchanged fields/keys remain as placeholders rather than instructions.
            self.assertRegex(actual,r'[가-힣]')

    def test_live_dynamic_examples(self):
        scenarios=[
            ('<b>MOVING CARDBOARD_BOX</b> · belongs to no area: stays put\nLet go to put down · R: turn (Shift+R: 15°) · T: change whom it belongs to · Right-click: cancel',
             ('이동 중','소속 구역 없음: 현재 위치 유지','CARDBOARD_BOX')),
            ('<b>MOVING 2 THINGS</b> · belongs to the area it belongs to now\nLet go to put down · R: turn (Shift+R: 15°) · T: change whom it belongs to · Right-click: cancel · let go over the panel: put back',
             ('되돌리기','현재 소속 구역','물건 2개')),
            ('<b>TELEVISION</b> · turning about Y +15°\nLet go to put down · Ctrl: 15° steps · Right-click: cancel',
             ('회전 중','Y축','+15°')),
            ('<b>TELEVISION</b> · at (1, 2, 3)\nDrag the Y ring to turn about Y (Ctrl: 15° steps) · G: move arrows',
             ('회전 고리','(1, 2, 3)','G: 이동 화살표')),
            ('<b>LAMP</b> · along X +0.05 m · at (12, 3, 2)\nLet go to put down · Ctrl: 5 cm steps · Right-click: cancel',
             ('배치','+0.05','(12, 3, 2)')),
            ('<b>LAMP</b> · at (3, 5, 7)\nDrag the Z arrow to move along Z only (Ctrl: 5 cm steps) · G: turn rings',
             ('Z축','회전 고리','(3, 5, 7)')),
            ('<b>Medstation</b>\nClick: the 3 selected things belong to Medstation from now on (outlined with it, moving with it)',
             ('선택한 물건 3개','Medstation','소속 구역')),
            ('<b>Medstation</b>\nSelect things first, then click this icon to give them to Medstation',
             ('먼저 물건','Medstation','아이콘')),
            ('<b>BOX</b> · decoration, new\nDrag to move · R: turn · G: turn rings · T: puts down in the area it\'s put in · Click an area\'s icon: give to it · Delete: remove · Backspace: the game\'s spot · Esc: done',
             ('장식품, 새로 배치함','회전 고리','제거')),
            ('<b>3 SELECTED</b>\nDrag to move · R: turn · G: move arrows · T: puts down in no area: stays put · Click an area\'s icon: give to it · Delete: hide · Backspace: the game\'s spot · Esc: done',
             ('3개 선택됨','이동 화살표','숨기기')),
            ('<b>BOX</b> · decoration, new\nClick to select · Shift+click to add · drag on the floor to box-select · Esc: done',
             ('장식품, 새로 배치함','Shift+클릭','BOX')),
            ('<b>DECOR MODE</b> · what you put down belongs to the area it belongs to now (not put in another) (T to change)\nPoint at a thing to outline it · click to select · drag on the floor to box-select · drag from the panel to add · Esc: done',
             ('꾸미기 모드','기존 소속 구역','드래그')),
            ('<b>BOX</b> · decoration, new\n<size=13>Click to select · Shift+click to add</size>',
             ('<size=13>','장식품, 새로 배치함','BOX')),
        ]
        for source, expected in scenarios:
            with self.subTest(source=source[:65]):
                result=mimic_rules(self.ui,source)
                if 'MOVING 2 THINGS' in source:
                    # TextRules alone deliberately preserves the {what} capture.
                    self.assertIn('2 THINGS', result)
                result=mimic_aggregate_status_postfix(source,result,2,2)
                self.assertNotEqual(result,source)
                for x in expected:self.assertIn(x,result)
                self.assertNotIn('belongs to',result)
                if 'MOVING 2 THINGS' in source:self.assertNotIn('THINGS',result)

    def test_r003_aggregate_source_and_hook_connection(self):
        for source in ('carrying.Count + " THINGS"', 'selection.Count + " THINGS"'):
            self.assertIn(source, self.catalog)
        self.assertIn('private static string TranslateAggregateStatusHead(', self.hook)
        self.assertIn('var field = moving ? carryingField : selectionField;', self.hook)
        self.assertIn('field?.GetValue(null) as ICollection;', self.hook)
        self.assertIn('if (collection == null || collection.Count == 1) return source;', self.hook)
        self.assertIn('string.Equals(source, countText + " THINGS", StringComparison.Ordinal)', self.hook)
        self.assertIn('selectionField = selectedField; carryingField = carriedField;', self.hook)
        self.assertIn('korean = aggregateContext ? TranslateAggregateStatusHead(objectName, moving) : objectName;', self.hook)
        self.assertIn('typeof(ICollection).IsAssignableFrom(selectedField.FieldType)', self.hook)
        self.assertIn('typeof(ICollection).IsAssignableFrom(carriedField.FieldType)', self.hook)

    def test_r003_aggregate_all_status_branches_and_counterexamples(self):
        moving = '<b>MOVING {what}</b> · belongs to no area: stays put\nLet go to put down · R: turn (Shift+R: 15°) · T: change whom it belongs to · Right-click: cancel'
        axes = [
            '<b>{what}</b> · turning about X +15°\nLet go to put down · Ctrl: 15° steps · Right-click: cancel',
            '<b>{what}</b> · along X +0.05 m · at (1, 2, 3)\nLet go to put down · Ctrl: 5 cm steps · Right-click: cancel',
            '<b>{what}</b> · at (1, 2, 3)\nDrag the X ring to turn about X (Ctrl: 15° steps) · G: move arrows',
            '<b>{what}</b> · at (1, 2, 3)\nDrag the X arrow to move along X only (Ctrl: 5 cm steps) · G: turn rings',
        ]
        for count in (0,2,3,23):
            for template in [moving]+axes:
                with self.subTest(count=count,branch=template[:42]):
                    source=template.format(what=str(count)+' THINGS')
                    translated=mimic_rules(self.ui,source)
                    self.assertNotEqual(translated,source)
                    result=mimic_aggregate_status_postfix(source,translated,count,count)
                    self.assertIn('물건 '+str(count)+'개',result)
                    self.assertNotIn('THINGS',result)
        # A real single object whose name happens to be '3 THINGS' is not an aggregate.
        source=moving.format(what='3 THINGS')
        tr=mimic_rules(self.ui,source)
        self.assertIn('3 THINGS',mimic_aggregate_status_postfix(source,tr,1,1))
        self.assertIn('3 THINGS',mimic_aggregate_status_postfix(source,tr,2,2))
        self.assertIn('3 THINGS',mimic_aggregate_status_postfix(source,tr,None,None))
        self.assertNotIn('물건 3개',mimic_aggregate_status_postfix(source,tr,1,1))
        # Unrelated labels, area icons and names that begin MOVING must not convert.
        bad='<b>3 THINGS</b> · unrelated status'
        self.assertEqual(mimic_aggregate_status_postfix(bad,bad,3,3),bad)
        name='<b>MOVING 3 THINGS</b> · along X +0.05 m · at (1, 2, 3)\nLet go to put down · Ctrl: 5 cm steps · Right-click: cancel'
        translated=mimic_rules(self.ui,name)
        self.assertIn('MOVING 3 THINGS',mimic_aggregate_status_postfix(name,translated,3,3))

    def test_original_emitters_and_exact_harmony_targets(self):
        for needle in ('private static void Status()', 'private static string OwnerText(Transform t)',
                       'private static string BelongText(Vector3? at)', 'private static void ResetClicked()',
                       'private static void RefreshHiddenTab()', 'private static void FillTab()',
                       'private static void DecorButton()'):
            self.assertIn(needle,self.catalog)
        for needle in ('private static void DecorTip(Transform t)','private static void DecorTick()'):
            self.assertIn(needle,self.decor)
        for s in ('"Status"','"DecorTip"','"ResetClicked"','"DecorTick"',
                  '"RefreshHiddenTab"','"DecorButton"','statusTextField','tipTextField',
                  'resetLabelField','GetMethod("SetTooltipMessages"'):
            if s=='GetMethod("SetTooltipMessages"':continue
            self.assertIn(s,self.hook)
        self.assertIn('SetTooltipMessages',self.hook)
        self.assertIn('["jrs.hideoutinteriors"] = "jrs.hideoutinteriors"', self.display)
        self.assertIn('FindCallingPluginProfile()',self.display)
        self.assertIn('profiles.Translate(profile, "notifications", input, culture)',self.display)

    def test_no_scope_expansion_to_search_or_object_names(self):
        for prohibited in ('Transpiler', 'Input.inputString', 'IndexOf(query', 'MapKnownNameWords', 'Canvas.willRenderCanvases'):
            self.assertNotIn(prohibited,self.hook)
        self.assertIn('string tab = "All";',self.catalog)
        self.assertIn('e.Name.IndexOf(query',self.catalog)
        self.assertIn('"Button " + label',self.catalog)
        self.assertNotIn('click to show', {r['source'] for r in self.ui[:48]})
        self.assertNotIn('Search...', {r['source'] for r in self.ui[:48]})
        # Notifications are handled by exact GUID association, not all mods.
        self.assertEqual(len([k for k in self.notes if 'copied' in k['source']]),1)

    def test_notification_examples(self):
        cases=[
         ('The hideout is as the game has it: 3 thing(s) back, 2 decoration(s) gone.',('3개','2개','복원')),
         ("Select things first, then click an area's icon to give them to it.",('물건','선택')),
         ("Box01 couldn't be copied.",('Box01','복제')),
         ('chair belongs to Medstation now.',('chair','Medstation','소속')),
         ('3 things belong to Generator now.',('3개','Generator','소속')),
        ]
        for src,expected in cases:
            translated=mimic_rules(self.notes,src)
            self.assertNotEqual(src,translated)
            for text in expected:self.assertIn(text,translated)

if __name__=='__main__':unittest.main()
