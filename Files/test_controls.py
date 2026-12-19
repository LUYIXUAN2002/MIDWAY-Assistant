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

class RecorderTests(unittest.TestCase):
    def key(self,name='Insert',code=45,state=0):
        return SimpleNamespace(keysym=name,keycode=code,state=state)
    def test_hold_is_not_confirmation(self):
        from shortcuts import Recorder
        r=Recorder()
        insert=self.key()
        self.assertEqual(r.press(insert),'preview')
        self.assertEqual(r.pending,'Insert')
        for _ in range(15):self.assertEqual(r.press(insert),'held')
        r.release(insert)
        self.assertEqual(r.press(insert),'confirmed')
    def test_change_preview_and_confirm(self):
        from shortcuts import Recorder
        r=Recorder()
        for event,expected in [(self.key(),'preview'),(self.key('Control_L',17),'modifier'),
                               (self.key('F8',119,4),'preview'),(self.key('F8',119,4),'confirmed')]:
            self.assertEqual(r.press(event),expected)
            r.release(event)
        self.assertEqual(r.pending,'Ctrl+F8')
    def test_preserve_on_failure(self):
        from shortcuts import rebind
        initial={'visibility':'['}
        with self.assertRaises(ValueError):rebind(initial,'guide','[',lambda v:self.fail())
        def fail(v):raise OSError()
        with self.assertRaises(OSError):rebind(initial,'visibility','Insert',fail)
        self.assertEqual(initial,{'visibility':'['})
    def test_save_and_clear(self):
        from shortcuts import rebind
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'keys.json'
            save=lambda m:persist(m,path)
            m=rebind(load(path),'visibility','Insert',save)
            self.assertEqual(load(path),{'visibility':'Insert'})
            rebind(m,'visibility','',save)
            self.assertEqual(load(path),{})
    def test_default_and_combination(self):
        self.assertEqual(chord(self.key('bracketleft',219)),'[')
        self.assertEqual(chord(self.key('K',75,13)),'Ctrl+Alt+Shift+K')
    def test_button_cycle(self):
        from shortcuts import button_caption
        self.assertEqual([button_caption(s) for s in (False,True,False)],['Record','Done','Record'])
