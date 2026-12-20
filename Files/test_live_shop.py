import unittest
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
import live_shop as shop,gate
class ShopTests(unittest.TestCase):
    def test_wallet(self):
        self.assertIn('6,366',shop.payment(1000,7366))
        self.assertIn('185',shop.payment(936,751))
        self.assertNotIn('✓',shop.payment(None,5000))
        self.assertNotIn('✓',shop.payment(50,None))
    def test_live(self):
        w=shop.Watch()
        sale=((1,102,1000,True),(0,45,2379,False))
        self.assertFalse(w.feed(sale))
        self.assertEqual(w.feed(sale),sale)
        self.assertEqual(shop.quote(sale,45),2379)
        self.assertFalse(w.feed(()))
        self.assertFalse(w.feed(sale))
        self.assertIsNone(shop.quote(sale+((2,45,2800,False),),45))
        self.assertEqual(shop.lines(sale,[107,75],34,7366)[0][-1],102)
        self.assertIn('Ready',shop.link(102,Counter([107,75]),34))
        self.assertFalse(shop.link(102,Counter(),34))
        self.assertIn('Vambrace',shop.link(109,Counter([109]),34))
    def test_blank(self):
        self.assertFalse(shop.scan(Image.new('RGB',(1250,610))))
        self.assertIsNone(gate.locate(Image.new('RGB',(768,432))))
        self.assertIsNone(shop.price(__import__('numpy').zeros((25,62,3),dtype='uint8')))
    def test_exit(self):
        if not gate.signs():self.skipTest('No fonts')
        im=Image.new('RGB',(768,432))
        im.paste(Image.fromarray(gate.signs()[0]).convert('RGB'),(500,90))
        self.assertIn('↗',gate.hint(gate.locate(im)))
    def test_map_marker(self):
        im=Image.new('RGB',(200,200),'black')
        d=ImageDraw.Draw(im)
        d.ellipse((75,70,90,85),fill='lime')
        self.assertIsNone(gate.minimap(im))
        d.ellipse((189,36,198,51),fill='lime')
        mark=gate.minimap(im)
        self.assertTrue(190<=mark[0]<200)
        field=__import__('numpy').zeros((302,525,3),dtype='uint8')
        from unittest.mock import patch
        for kind in range(3):
            with patch.object(gate,'doorway',return_value=(.81,kind,480,206)):
                msg=gate.hint(gate.guidance(field,mark if kind!=2 else None))
                self.assertIn(['Entrance here','Exit gate','Gate closed'][kind],msg)
                if kind!=2:self.assertIn('右上',msg)
                else:self.assertNotIn('Exit',msg)
    def test_shop_resources(self):
        self.assertEqual(len(shop.digits()[0]),len(shop.digits()[1]))
        self.assertEqual(len(gate.doors()),3)
        self.assertEqual(len(gate.pads()),3)
