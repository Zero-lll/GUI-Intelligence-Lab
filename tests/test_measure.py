import json
import unittest
from pathlib import Path
from scripts.release.measure import measure


class SelectionTest(unittest.TestCase):
    def test_replay(self):
        root = Path(__file__).resolve().parents[1]
        folder = root / 'docs/pro'
        raw = json.loads((folder/'requests35.json').read_text('utf8'))
        data = measure(raw)
        self.assertEqual(json.loads((folder/'five-models.json').read_text('utf8')), data)
        self.assertEqual(len(data['rows']), 16)
        self.assertEqual(len({q['scene'] for q in data['rows']}), 7)
        audit = data['audit']
        self.assertEqual((audit['attempts'], audit['cached']), (50, 8))
        self.assertEqual([m['hits'] for m in audit['stats']], [14,10,11,14,4])
        self.assertEqual([m['primaryHits'] for m in audit['stats']], [14,12,6,12,4])
        self.assertEqual([m['primaryDone'] for m in audit['stats']], [7,6,6,7,7])
        self.assertEqual([m['valid'] for m in audit['stats']], [16,11,16,16,16])
        self.assertEqual([m['p50ms'] for m in audit['stats']], [3649,3474,7158,4471,9778])
        self.assertEqual(sum(len(m['failed']) for m in audit['stats']),3)
        self.assertEqual(len({q['id'] for q in data['rows']}),16)
        for row in data['rows']:
            x,y,r,b = row['evidence']['box']
            self.assertEqual(row['hits'], [bool(p and x<=p[0]<r and y<=p[1]<b)
                                           for p in row['evidence']['points']])
