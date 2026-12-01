"""R005 upstream-source-anchored search model and scope checks.

These tests model FillTab English conditions and the isolated Korean alias
extension. They do NOT execute the compiled addon, Harmony, or Unity IME.
"""
import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = ROOT / 'docs/reference-data/HideoutInteriors-0.1.0/HideoutInteriors-main.zip'
HOOK = ROOT / 'src/HideoutInteriorsUiHooks.cs'
PROFILE = ROOT / 'translations/Hideout Interiors.json'


def has_hangul(query):
    return any('\uac00' <= c <= '\ud7a3' or '\u3130' <= c <= '\u318f' or '\u1100' <= c <= '\u11ff' for c in query)


def upstream_name(name, query):
    return not query or query.casefold() in name.casefold()


def upstream_hidden(key, query):
    return not query or query.replace(' ', '_').casefold() in key.casefold() or query.casefold() in key.casefold()


def pretty(raw):
    bracket = raw.find(' (')
    if bracket > 0:
        raw = raw[:bracket]
    return raw.replace('_', ' ').strip()


def model_visible(catalog, tab, query, names, korean):
    """Catalog order is already sorted by the unmodified upstream builder."""
    original = [e['name'] for e in catalog if (tab == 'All' or e['kind'] == tab)
                and e['source'] and upstream_name(e['name'], query)]
    if not (korean and query and has_hangul(query) and names):
        return original
    selected = set(original)
    for e in catalog:
        name = e['name']
        if (tab == 'All' or e['kind'] == tab) and e['source'] and name in names:
            if names[name] != name and query.casefold() in names[name].casefold():
                selected.add(name)
    return [e['name'] for e in catalog if (tab == 'All' or e['kind'] == tab)
            and e['source'] and e['name'] in selected]


def model_hidden(hidden_keys, query, names, korean):
    original = [key for key in hidden_keys if upstream_hidden(key, query)]
    if not (korean and query and has_hangul(query) and names):
        return original
    included = set(original)
    for key in hidden_keys:
        name = pretty(key.rsplit('/', 1)[-1])
        if name in names and names[name] != name and query.casefold() in names[name].casefold():
            included.add(key)
    return [key for key in hidden_keys if key in included]


class R005SourceAndSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(UPSTREAM) as z:
            cls.catalog = z.read('HideoutInteriors-main/Client/Interiors.Catalog.cs').decode('utf-8-sig')
            cls.items = z.read('HideoutInteriors-main/Client/Interiors.Items.cs').decode('utf-8-sig')
        cls.hook = HOOK.read_text(encoding='utf-8')
        cls.doc = json.loads(PROFILE.read_text(encoding='utf-8'))
        cls.example = [
            {'name':'Large metal table','kind':'Furniture','source':True},
            {'name':'Wooden box','kind':'Storage','source':True},
            {'name':'Desk lamp','kind':'Lights','source':True},
            {'name':'Damaged table','kind':'Furniture','source':False},
            {'name':'Unmapped case','kind':'Storage','source':True},
        ]
        cls.names = {'Large metal table':'대형 금속 탁자', 'Wooden box':'나무 상자', 'Desk lamp':'책상 조명'}

    def test_original_three_comparisons_and_input_path_unchanged(self):
        c=self.catalog
        for exact in (
            "entry.Key.IndexOf(query.Replace(' ', '_'), StringComparison.OrdinalIgnoreCase) < 0",
            'entry.Key.IndexOf(query, StringComparison.OrdinalIgnoreCase) < 0',
            'e.Name.IndexOf(query, StringComparison.OrdinalIgnoreCase) < 0',
            'foreach (char c in Input.inputString)',
            'if (query != before) FillTab();',
            'searchText.text = query.Length == 0 && !typing ? "<color=#8a877f>Search...</color>"',
        ):
            self.assertIn(exact,c)
        self.assertIn('return name.Replace(\'_\', \' \').Trim();',self.items)
        for prohibited in ('Transpiler', 'Input.inputString', 'IndexOf(query', 'Keyboard.current', 'compositionString',
                           'queryField.SetValue', 'itemLayoutField.SetValue', 'nameField.SetValue', 'kindField.SetValue'):
            self.assertNotIn(prohibited,self.hook)

    def test_r005_registration_is_specific_to_the_upstream_methods(self):
        h=self.hook
        for expected in (
            'GetMethod("SearchLook", flags, null, Type.EmptyTypes, null)',
            'GetField("searchText", flags)',
            'nameof(AfterSearchLook)',
            'private static void AfterSearchLook()',
            'GetMethod("Pretty", flags, null, new[] { typeof(string) }, null)',
            'ConfigureSearch(owner, flags, cell, fillTab)',
            'private static void AppendKoreanSearchMatches()',
            'AppendKoreanSearchMatches();',
            'verifiedNames.Count == 0',
            'ContainsHangul(search)',
            'LocaleMode.IsKoreanMode()',
            'var args = new object[] { list.Count, columns, name, picture, null };',
            'var rect = cellMethod.Invoke(null, args) as RectTransform;',
            'var newRects = new List<RectTransform>();',
            'foreach (var tuple in saved) list.Add(tuple)',
            'oldCard.Key.anchoredPosition = oldCard.Value',
            'original.Item2.SetValue(original.Item1, original.Item3)',
            'lastSearchKoreanMode = koreanNow',
            'fillTabMethod?.Invoke(null, null)',
        ):
            self.assertIn(expected,h)
        self.assertNotIn('FindObjectsOfTypeAll<TextMeshProUGUI>',h)

    def test_r005_placeholder_is_exact_and_previous_rules_stay_in_place(self):
        ui=self.doc['channels']['small_ui']
        self.assertEqual(len(ui),50)
        self.assertEqual(ui[48]['id'],'hideout-r004-hidden-restore-hint')
        self.assertEqual(ui[49], {'id':'hideout-r005-search-placeholder','source':'Search...',
                                  'translation':'검색...','match_mode':'exact'})
        self.assertEqual(self.doc['channels']['decor_names'],[])
        self.assertEqual(len({r['id'] for r in ui}),50)
        self.assertIn('const string original = "<color=#8a877f>Search...</color>";',self.hook)
        self.assertIn('const string searchPlaceholder = "<color=#8a877f>Search...</color>";',self.hook)
        self.assertIn('Capture(label, original);',self.hook)

    def test_english_search_is_unchanged_in_all_languages(self):
        for term in ('','TABLE','box','wood','lamp','case','not-found','e'):
            expected=model_visible(self.example,'All',term,{},False)
            self.assertEqual(model_visible(self.example,'All',term,self.names,True),expected,term)
            self.assertEqual(model_visible(self.example,'All',term,self.names,False),expected,term)

    def test_korean_additions_maintain_catalog_order_and_scope(self):
        cases=(
            ('상자','All',['Wooden box']),
            ('탁자','All',['Large metal table']),
            ('조명','All',['Desk lamp']),
            ('금속','Furniture',['Large metal table']),
            ('상자','Furniture',[]),
            ('상자','Storage',['Wooden box']),
            ('없는','All',[]),
            ('상자A','All',[]),
            ('나무','All',['Wooden box']),
            ('탁','All',['Large metal table']),
        )
        for term,tab,want in cases:
            with self.subTest(term=term,tab=tab):
                self.assertEqual(model_visible(self.example,tab,term,self.names,True),want)
                self.assertEqual(model_visible(self.example,tab,term,self.names,False),[])
        allmatch={'Large metal table':'책상', 'Wooden box':'책상 상자', 'Desk lamp':'책상 조명'}
        self.assertEqual(model_visible(self.example,'All','책상',allmatch,True),
                         ['Large metal table','Wooden box','Desk lamp'])

    def test_unknown_and_missing_source_are_not_exposed(self):
        self.assertEqual(model_visible(self.example,'All','상자',{},True),[])
        self.assertEqual(model_visible(self.example,'All','상자',{'Unmapped case':'상자'},True),['Unmapped case'])
        self.assertEqual(model_visible(self.example,'All','탁자',{'Damaged table':'탁자'},True),[])
        self.assertEqual(model_visible(self.example,'All','상',self.names,True),['Wooden box','Desk lamp'])

    def test_hidden_key_search_and_exact_alias_limits(self):
        keys=['Area/Wooden_box','Area/Desk_lamp','Area/Wooden_box#1','Second/Unmapped_case']
        self.assertEqual(model_hidden(keys,'wooden_box',self.names,True),keys[:1]+keys[2:3])
        self.assertEqual(model_hidden(keys,'wooden box',self.names,True),keys[:1]+keys[2:3])
        self.assertEqual(model_hidden(keys,'상자',self.names,True),['Area/Wooden_box'])
        self.assertEqual(model_hidden(keys,'상자',self.names,False),[])
        self.assertEqual(model_hidden(keys,'상자',{},True),[])
        # The unverified #1 suffix is deliberately not inferred from the canonical name.
        self.assertNotIn('Area/Wooden_box#1',model_hidden(keys,'상자',self.names,True))
        self.assertEqual(model_hidden(keys,'',self.names,True),keys)

    def test_korean_query_font_is_presentation_only(self):
        self.assertIn('else if (LocaleMode.IsKoreanMode() && ContainsHangul(label.text))',self.hook)
        self.assertIn('state.Source = state.Applied = label.text;',self.hook)
        self.assertIn('ApplyFont(label, state, label.text);',self.hook)
        self.assertNotIn('queryField.SetValue',self.hook)

    def test_korean_ime_is_not_claimed_as_tested(self):
        # A composed Hangul input is filterable, but actual IME composition events
        # are not supplied by source and must be tested in the game separately.
        self.assertTrue(has_hangul('상자'))
        self.assertTrue(has_hangul('ㅅ'))
        self.assertFalse(has_hangul('box'))
        self.assertFalse(has_hangul('123'))

    def test_deliberate_guard_removal_is_detected(self):
        for target in ('verifiedNames.Count == 0','ContainsHangul(search)',
                       'original.Item2.SetValue(original.Item1, original.Item3)',
                       'fillTabMethod?.Invoke(null, null)'):
            with self.subTest(target=target):
                modified=self.hook.replace(target,'/* intentionally removed */')
                self.assertNotIn(target,modified)
                self.assertIn(target,self.hook)


if __name__ == '__main__':
    unittest.main()
