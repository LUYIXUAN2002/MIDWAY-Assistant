from unittest import TestCase
from shop import advice,message,Hover
from inventory import ITEMS,Matcher
from PIL import Image
import numpy as np

class Shop(TestCase):
    def test_recipes(self):
        self.assertEqual(advice(43,[42],13),('ready',41,3000))
        self.assertEqual(advice(45,[42],13)[1],41)
        self.assertEqual(advice(108,[108],13)[0],'ready')
        self.assertEqual(advice(108,[],13)[0],'part')
        self.assertEqual(advice(63,[62],ITEMS[61]['heroes'][0])[0],'linked')
        self.assertEqual(advice(56,[],11)[0],'blocked')
        self.assertNotEqual(advice(56,[],0)[0],'blocked')
        self.assertIsNone(advice(0,[],13))
        self.assertIn('确认英雄',message(43,[42],0)[1])
    def test_pointer(self):
        icon=Image.fromarray(np.random.default_rng(17).integers(0,255,(12,16,3),dtype=np.uint8)).resize((60,44))
        pic=Image.new('RGB',(144,144))
        pic.paste(icon,(42,50))
        h=Hover()
        bank=Matcher({43:icon})
        self.assertEqual(h.identify(pic,bank,1152),43)
        self.assertEqual(h.identify(Image.new('RGB',pic.size),bank,1152),0)
