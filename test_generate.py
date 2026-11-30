import json
import unittest
from pathlib import Path
from generate import build, unique_occurrences, normalize

class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self.config=json.loads(Path(__file__).with_name('feladvany.json').read_text(encoding='utf-8'))
    def test_exact_solution(self):
        d=build(self.config); used={i for p in d['paths'].values() for i in p}
        self.assertEqual(''.join(c for i,c in enumerate(d['board']) if i not in used),normalize(self.config['megfejtes']))
        self.assertEqual(set(d['words']),set(d['paths']))
        self.assertTrue(unique_occurrences(d['board'],d['words'],d['paths'],d['rows'],d['cols']))
        for w,p in d['paths'].items(): self.assertEqual(''.join(d['board'][i] for i in p),w)
    def test_reproducible(self): self.assertEqual(build(self.config),build(self.config))
    def test_new_puzzle_id(self):
        old=build(self.config)['id']; self.config['feladvany_azonosito']='másik nap'; self.assertNotEqual(old,build(self.config)['id'])
    def test_invalid_duplicate(self):
        self.config['szavak']=['hó','HÓ']; self.assertRaises(ValueError,build,self.config)
    def test_normalize(self): self.assertEqual(normalize(' Mátyás király! '),'MÁTYÁSKIRÁLY')
if __name__=='__main__': unittest.main()
