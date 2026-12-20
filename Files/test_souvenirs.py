import unittest
from inventory import NAMES
from souvenirs import DATA,POOLS,FREQ,title,rank

class Souvenirs(unittest.TestCase):
    def test_offline_art(self):
        from souvenirs import picture,artwork
        self.assertEqual(set(map(int,artwork())),set(FREQ))
        for i in FREQ:self.assertGreaterEqual(min(picture(i).size),32)
    def test_snapshot(self):
        self.assertEqual(set(POOLS),set(range(10,41)))
        self.assertEqual(sum(map(len,POOLS.values())),953)
        self.assertEqual(sum(r[5]!=None for p in POOLS.values() for r in p),749)
        for h,rows in POOLS.items():
            self.assertEqual(DATA['heroes'][str(h)]['hero'],NAMES[h][0])
            self.assertEqual(len(rows),len(set(r[0] for r in rows)))
            for i,rate,n,flex,nd,pick,offers,take in rows:
                self.assertTrue(0<=rate<=100 and n>0)
                self.assertTrue(all(DATA['names'][str(i)]))
                if pick is not None:self.assertTrue(0<=pick<=100 and offers>0 and 0<=take<=100)
    def test_cm(self):
        self.assertEqual(len(rank(13)),31)
        self.assertEqual(len(rank(13,scope=3)),4)
        self.assertEqual(rank(13)[0][1:3],[51.4,3206])
        self.assertIn('天裔之杖',title(rank(13)[0][0]))
        self.assertEqual(rank(13,1)[0][5],61.3)
        self.assertEqual(rank(13,query='混沌献身'),rank(13,query='chaotic sacrifice'))
        self.assertEqual([r[0] for r in rank(13,1,ids={137,153,32})],[32,153,137])
        self.assertIsNone(rank(13,1,ids={137})[0][5])
    def test_filters(self):
        for h in POOLS:
            self.assertEqual(len(rank(h,scope=1))+len(rank(h,scope=2)),len(POOLS[h]))
            self.assertTrue(all(FREQ[r[0]]==1 for r in rank(h,scope=3)))
            self.assertFalse(any(r[4] for r in rank(h,scope=4)))
            self.assertFalse(rank(h,ids=set()))

class TestChoice(unittest.TestCase):
    def test_owned(self):
        from choice import owned,advice,Scan,report
        from souvenirs import picture
        from PIL import Image
        for h in (13,34):
            im=Image.new('RGB',(460,80),(25,18,25))
            self.assertFalse(owned(im,h))
            ids=tuple(r[0] for r in rank(h,1)[:2])
            for j,i in enumerate(ids):
                im.paste(picture(i).resize((44,44)),(165+j*52,16))
                self.assertEqual(owned(im,h),ids[:j+1])
            scan=Scan()
            self.assertFalse(scan.confirm(h,ids))
            self.assertEqual(scan.confirm(h,ids),ids)
            self.assertIn(title(ids[0]),advice(h,ids))
            self.assertFalse(scan.confirm(10,()))
        self.assertIn('40.7% / 55.5%',report(34,(22,)))
