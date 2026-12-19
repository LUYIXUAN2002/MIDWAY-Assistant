import unittest
from inventory import ICONS,ITEMS,Stable,Matcher,suggest,region,tiles,Image,np

class InventoryTest(unittest.TestCase):
    def test_builds(self):
        for i,x in ITEMS.items():
            for route in x['routes']:
                self.assertTrue(set(route)<=set(ICONS))
                self.assertIn((i,(),x['fee']),[r[1:] for r in suggest(route)])
                for hero in range(10,41):
                    self.assertEqual(any(r[1]==i for r in suggest(route,hero)),
                                     not x['heroes'] or hero in x['heroes'])
    def test_counts(self):
        def build(items,target):
            return next(r[2:] for r in suggest(items) if r[1]==target)
        self.assertEqual(build([108],42),((108,),990))
        self.assertEqual(build([108,108,43],41),((),3990))
        self.assertEqual(build([42,43],41),((),3000))
        self.assertEqual(build([42,45],41),((),3000))
        self.assertEqual(build([105,104],102),((),1000))
        self.assertFalse(suggest([0]*6))
    def test_stability(self):
        a=Stable()
        self.assertEqual(a.update([43]*6),[0]*6)
        self.assertEqual(a.update([43]*6),[43]*6)
        self.assertEqual(a.update([0]*6),[43]*6)
        self.assertEqual(a.update([0]*6),[0]*6)
    def test_simulated_hud(self):
        rng=np.random.default_rng(12)
        def sample():
            return Image.fromarray(rng.integers(0,256,(6,8,3),dtype=np.uint8)).resize((88,64))
        icons={i:sample() for i in ICONS}
        bank=Matcher(icons)
        for scale in [720,1080,1152,1440]:
            a=region(dict(width=round(scale*16/9),height=scale,left=0,top=0))
            hud=Image.new('RGB',(a['width'],a['height']),(37,36,35))
            for j,i in enumerate([42,43,108,108,45]):
                w,h=hud.width//3,hud.height//2
                hud.paste(icons[i].resize((w-3,h-2)),(w*(j%3)+2,h*(j//3)+1))
            self.assertEqual([bank.match(pic) for pic in tiles(hud)],[42,43,108,108,45,0])
        self.assertEqual(bank.match(sample()),0)
        self.assertEqual(Matcher({42:icons[42],43:icons[42]}).match(icons[42]),0)
if __name__=='__main__':unittest.main()
