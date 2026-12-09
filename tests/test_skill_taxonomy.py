import unittest
from skill_taxonomy import audit


def row(skill='Python', aliases=None):
    return {'skill': skill, 'aliases': ['Py'] if aliases is None else aliases}


def run(labels, taxonomy=None):
    return audit({'taxonomy': [row()] if taxonomy is None else taxonomy, 'labels': labels})


class TaxonomyTests(unittest.TestCase):
    def test_alias(self):
        self.assertEqual(run(['PY'])['matched_counts'], {'python': 1})

    def test_unicode(self):
        self.assertEqual(run(['ＰＹＴＨＯＮ'])['matched'], 1)

    def test_whitespace(self):
        self.assertEqual(run(['  data   science '], [row('Data Science', [])])['matched'], 1)

    def test_unknown(self):
        self.assertEqual(run(['Rust'])['unknown_counts'], {'rust': 1})

    def test_counts(self):
        self.assertEqual(run(['Py', 'Python', 'Rust'])['coverage'], 2/3)

    def test_empty(self):
        self.assertIsNone(run([])['coverage'])

    def test_alias_conflict(self):
        with self.assertRaises(ValueError):
            run([], [row(), row('Other', ['PY'])])

    def test_canonical_conflict(self):
        with self.assertRaises(ValueError):
            run([], [row(), row('Py', [])])

    def test_duplicate_skill(self):
        with self.assertRaises(ValueError):
            run([], [row(), row('PYTHON', [])])

    def test_redundant_alias(self):
        self.assertEqual(run(['Py'], [row(aliases=['Py', 'PY'])])['matched'], 1)

    def test_distinct_languages(self):
        self.assertEqual(run(['JavaScript'], [row('Java', [])])['matched'], 0)

    def test_punctuation(self):
        self.assertEqual(run(['C++', 'C#'], [row('C', [])])['matched'], 0)

    def test_invalid_label(self):
        for value in (None, 1, '', 'a\u200bb', 'x'*201):
            with self.subTest(value=value), self.assertRaises(ValueError):
                run([value])

    def test_schema(self):
        with self.assertRaises(ValueError):
            audit({'taxonomy': [row()], 'labels': [], 'extra': 1})

    def test_invalid_aliases(self):
        with self.assertRaises(ValueError):
            run([], [row(aliases='Py')])

    def test_empty_taxonomy(self):
        with self.assertRaises(ValueError):
            run([], [])
