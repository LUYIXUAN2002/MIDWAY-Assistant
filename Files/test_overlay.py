import unittest,base64,re
from overlay import Edge,opacity
from inventory import NAMES
from souvenirs import DATA
from announcement import announcement
from rewardmap import font,draw_map
from types import SimpleNamespace
class TestOverlay(unittest.TestCase):
    def test_limits(self):
        self.assertEqual([opacity(x) for x in (-1,50,200,'bad')],[20,50,100,100])
    def test_toggle(self):
        e=Edge()
        self.assertEqual([e.poll('[',keys.__contains__) for keys in (set(),{219},{219},set(),{219})],[False,True,False,False,True])
    def test_rebind(self):
        e=Edge()
        self.assertFalse(e.poll('',{219}.__contains__))
        self.assertFalse(e.poll('[',{219,17}.__contains__))
        self.assertTrue(Edge().poll('Ctrl+F7',{17,118}.__contains__))
    def test_names(self):
        for en,zh in [*NAMES.values(),*DATA['names'].values()]:
            self.assertRegex(en,'[A-Za-z]')
            self.assertRegex(zh,'[一-鿿]')
    def test_voice(self):
        line='Possible big gold. row 4 column 6, row 1 column 3'
        en,zh=announcement(line).split('|')
        self.assertEqual(en,line)
        self.assertEqual(base64.b64decode(zh).decode(),'大金袋可能在第4行第6列，第1行第3列')
    def test_map(self):
        w=SimpleNamespace(rewards=[(None,n,False) for n in ('goldB','goldS','book','Heart')]*6)
        self.assertEqual(draw_map(w,'START 初始布局').size,(1080,700))
        for s in ['GB 500 Big 大袋','GS 150 Small 小袋','BO Book 书','HA Life 生命']:
            self.assertLess(font(25).getlength(s),260)
        self.assertLess(font(24).getlength('PARTIAL • Amber uncertain 橙框待确认'),590)
