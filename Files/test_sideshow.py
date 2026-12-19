import unittest
from unittest.mock import patch
from pathlib import Path
from sideshow import *
class TestSideshows(unittest.TestCase):
    def test_synthetic_titles(self):
        for lang,faces in enumerate([['LiberationSerif-Bold.ttf','timesbd.ttf'],['NotoSansCJK-Bold.ttc','msyhbd.ttc']]):
            for face in faces:
                try:font=ImageFont.truetype(face,18);break
                except OSError:pass
            else:self.skipTest('No matching font')
            for i,r in enumerate(SHOWS):
                im=Image.new('RGB',(2048,1152))
                ImageDraw.Draw(im).text((161,156),r[lang].upper(),font=font,fill='#f8e1ba',anchor='mm')
                self.assertEqual(identify(im),i)
    def test_unknown(self):
        for color in ['black','white','blue']:self.assertIsNone(identify(Image.new('RGB',(800,450),color)))
    def test_lock(self):
        lock=Lock()
        self.assertEqual([lock.feed(i) for i in [0,0,1,1]+[None]*5],[None,0,0,1,1,1,1,1,None])
    def test_path(self):
        points=[(10,90),(190,90),(100,30)]
        curve=path(points)
        np.testing.assert_allclose(curve[[0,-1,40]],points)
        im=Image.new('RGB',(200,100))
        ImageDraw.Draw(im).ellipse((93,23,107,37),fill='red')
        self.assertTrue(red_on_path(im,curve))
        self.assertFalse(red_on_path(im,path(points[:2])))
    def test_track(self):
        def marker(x):
            im=Image.new('RGB',(400,225))
            ImageDraw.Draw(im).rectangle((x-4,50,x+4,58),fill='white')
            return im
        ref=patch(marker(50),(50,54))
        self.assertEqual(follow(marker(61),(50,54),ref),(61,54))
        self.assertIsNone(follow(marker(90),(50,54),ref))
        np.testing.assert_allclose(correction([(0,30),(100,30)],(61,54)),[0,-24])
        self.assertIsNone(correction([(0,0),(0,0)],(20,10)))
    def test_hidden(self):
        s=Path(__file__).with_name('app.py').read_text(encoding='utf8')
        self.assertEqual(s.count("change_view('test')"),2)
        self.assertIn("if target=='test':\n        import sideshow",s)
        self.assertNotIn('sideshow',s[s.index('items_button=tk.Button'):s.index('def settings(')])
