"""R004 scope/source contract and synthetic display transformation tests.

Static checks and a separate Python model; NOT a C# build or an in-game run.
The supplied upstream ZIP contains no actual hideout Transform.name inventory.
"""
import hashlib
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = ROOT / 'docs/reference-data/HideoutInteriors-0.1.0/HideoutInteriors-main.zip'
PROFILE = ROOT / 'translations/Hideout Interiors.json'
HOOK = ROOT / 'src/HideoutInteriorsUiHooks.cs'


def chosen_name(name, names, korean=True, uppercase=False):
    """Independent model of the exact, canonical-name lookup contract."""
    if not korean:
        return name
    if name in names:
        return names[name]
    if uppercase:
        matches = [value for source, value in names.items() if source.upper() == name]
        if len(matches) == 1:
            return matches[0]
    return name


def cell_label(original, names, korean=True):
    suffix = '\n<size=11>click to show</size>'
    if not original.endswith(suffix):
        return chosen_name(original, names, korean)
    name = original[:-len(suffix)]
    return chosen_name(name, names, korean) + ('\n<size=11>클릭하여 다시 표시</size>' if korean else suffix)


def status_item(source, rendered, names, korean=True):
    if not korean or not source.startswith('<b>'):
        return rendered
    match = re.match(r'<b>(.*?)</b>(.*)', source, re.S)
    if not match:
        return rendered
    head, rest = match.groups()
    moving = head.startswith('MOVING ')
    if moving or rest.startswith(' · '):
        obj = head[7:] if moving else head
        ko = chosen_name(obj, names, korean, uppercase=True)
        if obj != ko:
            head_before = f'<b>{obj} 이동 중' if moving else f'<b>{obj}</b>'
            head_after = f'<b>{ko} 이동 중' if moving else f'<b>{ko}</b>'
            if rendered.startswith(head_before):
                rendered = head_after + rendered[len(head_before):]
    click = re.search(r'\nClick: the (.*?) belongs to ', source)
    if click:
        obj = click.group(1)
        ko = chosen_name(obj, names, korean)
        text = f'클릭: 이제 {obj}의 소속 구역'
        if ko != obj:
            rendered = rendered.replace(text, f'클릭: 이제 {ko}의 소속 구역')
    return rendered


class HideoutR004(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(PROFILE.read_text(encoding='utf-8'))
        cls.hook = HOOK.read_text(encoding='utf-8')
        with zipfile.ZipFile(UPSTREAM) as archive:
            cls.original = {p: archive.read('HideoutInteriors-main/Client/'+p).decode('utf-8-sig')
                            for p in ('Interiors.Catalog.cs','Interiors.Items.cs','Interiors.Decor.cs')}

    def test_channel_and_actual_name_evidence_limit(self):
        self.assertEqual(self.doc['mod_id'], 'jrs.hideoutinteriors')
        self.assertEqual(self.doc['mod_version'], '0.1.0')
        self.assertEqual(len(self.doc['channels']['small_ui'][:49]), 49)
        self.assertEqual(self.doc['channels']['decor_names'], [],
                         'Do not fabricate Unity scene names from readme examples')
        self.assertEqual(self.doc['channels']['small_ui'][48], {
            'id': 'hideout-r004-hidden-restore-hint', 'source':'click to show',
            'translation':'클릭하여 다시 표시', 'match_mode':'exact'})
        self.assertEqual(len({r['id'] for r in self.doc['channels']['small_ui']}),len(self.doc['channels']['small_ui']))

    def test_source_calls_and_forbidden_mutations(self):
        catalog=self.original['Interiors.Catalog.cs']
        items=self.original['Interiors.Items.cs']
        self.assertIn('string name = Pretty(t.name);', catalog)
        self.assertIn('new Entry { Key = key, Name = name, Kind = KindOf(t.name), Source = t }', catalog)
        self.assertIn('catalog.OrderBy(e => Array.IndexOf(Kinds, e.Kind)).ThenBy(e => e.Name',catalog)
        self.assertIn('e.Name.IndexOf(query, StringComparison.OrdinalIgnoreCase)', catalog)
        self.assertIn('RectTransform cell = Cell(n++, columns, Pretty(entry.Key.Substring',catalog)
        self.assertIn('Text("Name", r, name, 12,',catalog)
        self.assertIn('private static string ItemKey(HideoutArea area, Transform thing)',items)
        self.assertIn('private static Transform Resolve(string key)',items)
        self.assertIn("return name.Replace('_', ' ').Trim();",items)
        self.assertIn('File.WriteAllText(itemsFile, JsonConvert.SerializeObject(itemLayout',items)
        self.assertIn('File.WriteAllText(decorFile, JsonConvert.SerializeObject(decorLayout',self.original['Interiors.Decor.cs'])
        for prohibited in ['Transpiler','Input.inputString','IndexOf(query','GlobalTransformNamePatch','OnGUI','JsonConvert.SerializeObject','ItemKey(', 'Resolve(']:
            self.assertNotIn(prohibited,self.hook)

    def test_exact_patch_registration_and_no_global_label_scan(self):
        h=self.hook
        for needle in ['AssemblyName = "HideoutInteriors"', 'TypeName = "HideoutInteriors.Interiors"',
                       'GetMethod("Cell", flags', 'typeof(UnityEngine.UI.RawImage).MakeByRefType()',
                       'cell.ReturnType == typeof(RectTransform)',
                       'harmony.Patch(cell, postfix: new HarmonyMethod',
                       'nameof(AfterCell)', 'private static void AfterCell(RectTransform __result, string __2)',
                       '__result.Find("Name")', 'string.Equals(label.text, __2, StringComparison.Ordinal)',
                       'Capture(label, __2, true)',
                       'LoadVerifiedNames(data)', 'doc.channels.TryGetValue(DecorNames',
                       'verifiedNames.Contains(__2)', 'state.IsCatalogCell',
                       'if (!LocaleMode.IsKoreanMode()', 'TranslateDynamicItemName',
                       'RefreshLanguage()', 'AfterStatus()', 'AfterDecorTip()']:
            self.assertIn(needle,h)
        self.assertNotIn('FindObjectsOfTypeAll<TextMeshProUGUI>',h)
        self.assertIn('uppercaseNames.Remove(upper); ambiguous.Add(upper)',h)
        self.assertIn('const string suffix = "\\n<size=11>click to show</size>";',h)

    def test_single_exact_name_and_hidden_hint(self):
        mock={'Sample lamp':'시험용 램프', 'Large storage case':'대형 보관함'}
        cases=[
            ('Sample lamp','시험용 램프'),
            ('Sample lamp\n<size=11>click to show</size>', '시험용 램프\n<size=11>클릭하여 다시 표시</size>'),
            ('Unknown asset\n<size=11>click to show</size>', 'Unknown asset\n<size=11>클릭하여 다시 표시</size>'),
            ('Sample lamp#2\n<size=11>click to show</size>', 'Sample lamp#2\n<size=11>클릭하여 다시 표시</size>'),
            ('small sample lamp', 'small sample lamp'),
            ('Large storage case','대형 보관함')]
        for src,dest in cases:
            with self.subTest(src=src):self.assertEqual(cell_label(src,mock),dest)
            self.assertEqual(cell_label(src,mock,False),src)
        self.assertEqual(chosen_name('SAMPLE LAMP',mock,uppercase=True),'시험용 램프')
        self.assertEqual(chosen_name('SAMPLE',mock,uppercase=True),'SAMPLE')
        self.assertEqual(chosen_name('BOX',{'box':'상자','BOX':'박스'},uppercase=True),'박스')

    def test_dynamic_status_tooltip_and_area_header_negative_cases(self):
        mock={'Sample lamp':'시험용 램프'}
        cases=[
           ('<b>MOVING SAMPLE LAMP</b> · belongs to something', '<b>SAMPLE LAMP 이동 중</b> · 소속 구역: 창고',
            '<b>시험용 램프 이동 중</b> · 소속 구역: 창고'),
           ('<b>SAMPLE LAMP</b> · decoration, new\nClick to select', '<b>SAMPLE LAMP</b> · 장식품, 새로 배치함\n클릭: 선택',
            '<b>시험용 램프</b> · 장식품, 새로 배치함\n클릭: 선택'),
           ('<b>SAMPLE LAMP</b> · at 1,2,3\nMove', '<b>SAMPLE LAMP</b> · 위치 1,2,3\n이동',
            '<b>시험용 램프</b> · 위치 1,2,3\n이동'),
           ('<b>Some area</b>\nClick: the Sample lamp belongs to Some area from now on',
            '<b>Some area</b>\n클릭: 이제 Sample lamp의 소속 구역을 Some area(으)로 변경합니다.',
            '<b>Some area</b>\n클릭: 이제 시험용 램프의 소속 구역을 Some area(으)로 변경합니다.'),
           ('<b>SAMPLE LAMP</b>\nSelect things first, then click this icon',
            '<b>SAMPLE LAMP</b>\n먼저 물건을 선택',
            '<b>SAMPLE LAMP</b>\n먼저 물건을 선택'),
           ('<b>3 SELECTED</b>\nSome instruction', '<b>3개 선택됨</b>\n일부 안내',
            '<b>3개 선택됨</b>\n일부 안내'),
           ('<b>UNKNOWN ASSET</b> · at 1,2,3', '<b>UNKNOWN ASSET</b> · 위치 1,2,3',
            '<b>UNKNOWN ASSET</b> · 위치 1,2,3'),
        ]
        for source,rendered,want in cases:
            with self.subTest(source=source[:45]):
                self.assertEqual(status_item(source,rendered,mock),want)
                self.assertEqual(status_item(source,rendered,mock,False),rendered)

    def test_original_ref_and_existing_round_prefix(self):
        with zipfile.ZipFile(UPSTREAM) as src, zipfile.ZipFile(ROOT/'docs/reference-data/HideoutInteriors-0.1.0/HideoutInteriors-main.zip') as stored:
            self.assertEqual(src.namelist(),stored.namelist())
            for key in src.namelist():
                self.assertEqual(hashlib.sha256(src.read(key)).digest(),hashlib.sha256(stored.read(key)).digest())
        self.assertEqual([x['id'] for x in self.doc['channels']['small_ui'][:17]][:2],
                         ['hideout-r002-ui-01','hideout-r002-ui-02'])
        self.assertEqual(self.doc['channels']['small_ui'][47]['id'],'hideout-r003-031')


if __name__=='__main__':unittest.main()
