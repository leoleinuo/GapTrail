import json
import unittest
from unittest.mock import patch

import scout


class ReportTests(unittest.TestCase):
    def test_script_like_titles_are_json_only(self):
        title = '</script><img src=x onerror=alert(1)>'
        self.assertNotIn(title, scout.render({'title': title}, 'report'))

    def test_generated_page_matches_sources(self):
        sample = json.loads((scout.ROOT / 'web/sample.json').read_text(encoding='utf-8'))
        expected = scout.render(sample, 'sample').encode()
        self.assertEqual(expected, (scout.ROOT / 'docs/index.html').read_bytes())

    def test_private_and_invalid_names_rejected(self):
        with self.assertRaises(ValueError):
            scout.repo({'private': True})
        with self.assertRaises(ValueError):
            scout.collect('', ['owner/..'])

    @patch('scout.search')
    def test_public_partial_results_are_marked(self, search):
        search.side_effect = [
            {'items': [dict(full_name='owner/repo', stargazers_count=25, pushed_at='2026-01-01')]},
            {'total_count': 0, 'items': []}, RuntimeError('rate limit')]
        result = scout.collect('demo')
        self.assertEqual(result['warnings'], ['closed'])
        self.assertEqual(result['totals'], {'open': 0})


if __name__ == '__main__':
    unittest.main()
