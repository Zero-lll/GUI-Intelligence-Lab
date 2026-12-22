import json
import re
import unittest
from pathlib import Path
from scripts.release.replay_choice import replay
from scripts.experiments.trial36 import summarize


class Delivery(unittest.TestCase):
    def test_docs(self):
        for file in ['README.md','docs/pro/v36/changes.md']:
            f=Path(file)
            for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):
                if link.startswith(('https:','http:','#')):continue
                self.assertTrue((f.parent/link.split('#')[0]).exists(),link)

    def test_export(self):
        choice=json.loads(Path('docs/pro/v36/example.json').read_bytes())
        self.assertEqual(len(replay(choice)),2)
        choice['ranking'][0]['hits']+=1
        with self.assertRaises(ValueError):replay(choice)

    def test_trial(self):
        r=dict(role='product',session=1,view='old',seconds=90,denominator=1,review=0,reasons=0,completed=0)
        self.assertEqual(summarize([r])['product']['incomplete'],1)
        self.assertEqual(summarize([r,dict(r,view='new')])['product']['new']['completed'],0)
        with self.assertRaises(ValueError):summarize([r,r])
