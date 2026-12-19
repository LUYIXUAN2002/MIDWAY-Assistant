from pathlib import Path
from event_tools import *
import unittest,tempfile,random,itertools
from PIL import ImageDraw

class Events(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len(set(x[0] for x in GAMES)),16)
        for en,zh,tip,cn in GAMES:
            self.assertRegex(zh,'[一-鿿]')
            self.assertRegex(cn,'[一-鿿]')
            self.assertTrue(tip)
    def test_scores(self):
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/'test.json'
            self.assertEqual(record(3,0,f),[])
            record(3,12,f)
            self.assertEqual(record(3,4,f),[12,4])
            self.assertEqual(record(8,7,f),[7])
            with self.assertRaises(ValueError):record(3,-2,f)
            self.assertEqual(record(3,0,f),[12,4])
    def test_mine_deductions(self):
        self.assertEqual(mines(['F1?']),({(0,2)},set()))
        self.assertEqual(mines(['?1.']),(set(),{(0,0)}))
        self.assertEqual(mines(['?1?']),(set(),set()))
        self.assertEqual(mines(['???','11.']),({(0,2)},set()))
        self.assertEqual(mines(['???','12.']),(set(),{(0,2)}))
        with self.assertRaises(ValueError):mines(['F0.'])
    def test_random_boards(self):
        rng=random.Random(12)
        allcells=list(itertools.product(range(7),range(9)))
        for _ in range(150):
            hidden=set(rng.sample(allcells,12))
            board=[['?']*9 for _ in range(7)]
            for i,j in allcells:
                if rng.random()<.5:continue
                board[i][j]='F' if (i,j) in hidden else str(sum(max(abs(i-x),abs(j-y))<=1 for x,y in hidden))
            safe,danger=mines(board)
            self.assertFalse(safe & hidden)
            self.assertFalse(danger-hidden)
    def test_longest(self):
        self.assertEqual(swaps(['RRGRR','BPRYB','OYOBO'])[0][:2],(5,5))
        self.assertFalse(swaps(['???','?R?','???']))
        self.assertFalse(swaps(['RGB','GBR','BRG']))
    def test_estimates(self):
        im=Image.new('RGB',(350,150))
        pen=ImageDraw.Draw(im)
        for i,c in enumerate(PALETTE.values()):pen.rectangle((50*i,0,50*i+49,149),fill=c)
        self.assertEqual(read_gems(im,3,7),[list('ROYGBP?')]*3)
    def test_hidden_in_settings(self):
        s=Path(__file__).with_name('app.py').read_text(encoding='utf8')
        self.assertIn("if target=='events':\n        import event_tools",s)
        self.assertNotIn("change_view('events')",s[s.index('items_button=tk.Button'):s.index('def settings(')])
