import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from PIL import Image
from hero_reader import HeroLock,identify,bank
from shortcuts import valid,load,persist,chord
class Controls(unittest.TestCase):
    def test_only_visibility_default_or_duplicates(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'keys.json'
            self.assertEqual(load(path),{'visibility':'['})
            self.assertFalse(valid(dict(items='Ctrl+K',save='Ctrl+K')))
            self.assertFalse(valid(dict(items='Unknown')))
            custom={'guide':'Ctrl+Shift+A','items':'F8'}
            persist(custom,path)
            self.assertEqual(load(path),custom)
            persist({},path)
            self.assertEqual(load(path),{})
            path.write_text('bad')
            self.assertEqual(load(path),{})
    def test_keys(self):
        self.assertEqual(chord(SimpleNamespace(keysym='a',state=5,keycode=65)),'Ctrl+Shift+A')
    def test_stable_name(self):
        h=HeroLock()
        self.assertEqual([h.feed(x) for x in [13,13,0,14,13,25,25,25]],[0,13,13,13,13,13,13,25])
        for _ in range(16):h.feed(0)
        self.assertEqual(h.current,0)
    def test_roster(self):
        self.assertEqual(set(bank()[0]),set(range(10,41)))
        for shade in ['black','white','gray']:
            self.assertEqual(identify(Image.new('RGB',(210,20),shade)),0)
