import unittest
from inventory import ICONS,ITEMS,Stable,Matcher,suggest,region,tiles,Image,np

class InventoryTest(unittest.TestCase):
    def test_display_catalog(self):
        from inventory import ART
        self.assertEqual(set(ART),set(ICONS)|set(ITEMS)|{44})
        self.assertEqual(ART[41],'apex')
        self.assertEqual(ART[44],'recipe')
        self.assertEqual(ART[43],'reaver')

    def test_icon_cache_and_scanner(self):
        import tempfile, queue, threading, io
        from unittest.mock import patch
        from inventory import ART,load_bank
        raw=io.BytesIO()
        Image.new("RGB",(88,64),"navy").save(raw,format="PNG")
        with tempfile.TemporaryDirectory() as folder, patch.dict("os.environ",{"LOCALAPPDATA":folder}):
            for cached in (False,True):
                q=queue.Queue()
                def download(url,timeout):
                    return io.BytesIO(raw.getvalue())
                with patch("urllib.request.urlopen",side_effect=download) as request:
                    load_bank(q,threading.Event())
                    bank=q.get_nowait()
                    self.assertEqual(set(bank.ids),set(ICONS))
                    self.assertEqual(set(bank.images)|set(q.get_nowait()),set(ART))
                    if cached:request.assert_not_called()
            with patch.dict("os.environ",{"LOCALAPPDATA":folder+"/empty"}),patch("urllib.request.urlopen",side_effect=OSError):
                load_bank(q,threading.Event())
                self.assertFalse(q.get_nowait().ids)
                self.assertFalse(q.get_nowait())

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
    def test_live_and_replay_layouts(self):
        from inventory import capture_area,aligned,plans
        game=dict(left=0,top=0,width=2048,height=1152)
        self.assertEqual(region(game),dict(left=1192,top=1004,width=211,height=104))
        self.assertEqual(region(game,True),dict(left=1156,top=1003,width=219,height=108))
        cap=capture_area(game)
        rng=np.random.default_rng(7)
        for replay in (True,False):
            crop=rng.integers(0,255,(cap['height'],cap['width'],3),dtype=np.uint8)
            a=region(game,replay)
            for k in [1,2]:
                x=round(a['left']-cap['left']+a['width']*k/3)
                crop[:,x-3:x+3]=30
            view,rect=aligned(Image.fromarray(crop),game)
            self.assertEqual(rect,a)
        self.assertIn((61,(63,64)),[(r[1],r[2]) for r in plans([62],13)])

    def test_manual_inventory(self):
        from pathlib import Path
        src=Path(__file__).with_name("app.py").read_text(encoding="utf-8")
        self.assertNotIn('after(400,show_items)',src)
        self.assertIn("root.bind('<F3>',show_items)",src)
        self.assertLess(src.index("command=show_items"),src.index("command=open_guide"))

    def test_live_sequence(self):
        from inventory import AutoWatch,plans
        rng=np.random.default_rng(23)
        icons={i:Image.fromarray(rng.integers(0,256,(7,9,3),dtype=np.uint8)).resize((88,64)) for i in ICONS}
        bank=Matcher(icons)
        for h in (720,1080,1152,1440,2160):
            game=dict(left=-1920,top=10,width=round(h*16/9),height=h)
            area=region(game)
            watch=AutoWatch()
            def step(ids):
                frame=Image.new('RGB',(area['width'],area['height']),(25,22,24))
                for j,i in enumerate(ids):
                    if i:
                        x,y=j%3,j//3
                        a,b=round(x*frame.width/3),round(y*frame.height/2)
                        dx,dy=round((x+1)*frame.width/3)-a,round((y+1)*frame.height/2)-b
                        frame.paste(icons[i].resize((dx-4,dy-4)),(a+2,b+2))
                return watch.read(frame,area,bank)
            current=[0]*6
            for ids in ([42],[42,43],[0,43,0,0,0,42],[0,45,0,0,0,42],[45],[]):
                expected=ids+[0]*(6-len(ids))
                self.assertEqual(step(ids),current)
                current=expected
                self.assertEqual(step(ids),expected)
                for _ in range(10):self.assertEqual(step(ids),expected)
                if 42 in ids and len(ids)>1:
                    target=plans(expected)[0]
                    self.assertEqual(target[1:4],(41,(),3000))
                if not ids:self.assertFalse(plans(current))

if __name__=='__main__':unittest.main()
