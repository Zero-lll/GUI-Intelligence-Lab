import json
from pathlib import Path
import tempfile
import unittest
from scripts.release.measure import measure, rows_for
from scripts.release.review import verified, paired, billing
from scripts.release.plan36 import plan, catalog

folder = Path('docs/pro')

class Evidence(unittest.TestCase):
    def setUp(self):
        self.log=json.loads((folder/'requests35.json').read_bytes())

    def test_sensitivity(self):
        d=verified(folder)
        a=d['review']
        self.assertEqual([x['primaryHits'] for x in d['audit']['stats']][::3],[14,12])
        self.assertEqual([x['hits'] for x in d['audit']['stats']][::3],[14,14])
        removed={r['scene']:(r['n'],*r['hits'][::3]) for r in a['leaveOut']}
        self.assertEqual(removed['社区论坛'],(15,14,13))
        self.assertEqual(removed['在线工具'],(15,13,14))
        self.assertEqual(d['audit']['stats'][4]['smallHits'],0)
        self.assertEqual(d['audit']['stats'][4]['valid'],16)
        self.assertEqual(d['audit']['stats'][1]['valid'],11)
        self.assertEqual(sum(p['shared'] for p in a['ledger']),7)
        self.assertTrue(all(p['interval95'] is None for p in a['pairs']))

    def test_wrong_expected_value_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)
            (f/'requests35.json').write_bytes((folder/'requests35.json').read_bytes())
            wrong=measure(self.log)
            wrong['audit']['stats'][0]['hits']=15
            (f/'five-models.json').write_text(json.dumps(wrong),'utf8')
            with self.assertRaisesRegex(ValueError,'differs'):verified(f)

    def test_no_common(self):
        for p in self.log['pages']:
            p['results'][0].update(state='failed',data=None)
        d=measure(self.log)
        self.assertEqual(d['rows'],[])
        self.assertEqual(len(d['audit']['missing']),7)
        self.assertIsNone(d['audit']['stats'][0]['macro'])
        for p in self.log['pages']:
            for r in p['results']:r.update(state='failed',data=None)
        self.assertTrue(all(s['primaryDone']==0 for s in measure(self.log)['audit']['stats']))

    def test_no_hit_and_partial_missing(self):
        for p in self.log['pages']:
            for r in p['results']:
                if r['data']:r['data']['points']={}
        d=measure(self.log)
        self.assertTrue(all(s['hits']==0 and s['tokensPerHit'] is None for s in d['audit']['stats']))
        self.log['pages'][1]['results'][0].update(state='failed',data=None)
        d=measure(self.log)
        self.assertEqual(len(d['audit']['missing']),1)
        self.assertTrue(d['rows'])
        self.assertTrue(all(s['macro'] is None for s in d['audit']['stats']))

    def test_duplicate(self):
        p=self.log['pages'][0]
        p['targets'].append(p['targets'][0])
        with self.assertRaisesRegex(ValueError,'duplicate'):measure(self.log)

    def test_boundary(self):
        p=self.log['pages'][0]
        p.update(w=100,h=100,targets=[dict(id='a',question='q',box=[1,1,5,5],fine=True)])
        p['results']=[dict(data={'points':{'a':x}}) for x in ([10,10],[49.99,49],[50,49],[-1,4],[1000,0],None)]
        r=next(rows_for(p))
        self.assertEqual(r['hits'],[True,True,False,False,False,False])
        self.assertEqual(r['invalid'],[False,False,False,True,True,True])

    def test_cluster_and_receipts(self):
        rows=[dict(page=i,scene='A',hits=[i%2==0,False]) for i in range(30)]
        self.assertEqual(paired(rows,0,1),paired(rows+rows,0,1))
        self.assertIsNotNone(paired(rows,0,1)['interval95'])
        attempts=[dict(cached=False,receipt='a',fen=2,state='failed'),dict(cached=False,receipt='b',fen=6,state='done'),dict(cached=True)]
        self.assertEqual(billing(attempts,0),dict(totalFen=8,perHitFen=None))
        self.assertEqual(billing(attempts,1)['perHitFen'],8)
        del attempts[0]['receipt']
        self.assertIsNone(billing(attempts,1)['totalFen'])

    def test_sampling(self):
        self.assertEqual(sum(len(p['targets']) for p in catalog()),1763)
        p=plan()
        self.assertEqual(p,plan())
        self.assertFalse(p['withinBudget'])
        self.assertEqual(p['reserveFen'],2170)
        self.assertFalse(set(t['sha'] for t in p['pages'])&set(t['sha'] for t in self.log['pages']))
        self.assertEqual(len(plan(arm='zh')['pendingTranslations']),sum(len(t['targets']) for t in p['pages']))
        self.assertEqual(plan(mode='repeat',n=1,repeats=2,arm='single')['calls'],160)
        with self.assertRaises(ValueError):plan(n=999)
        with self.assertRaises(ValueError):plan(budget=-1)
