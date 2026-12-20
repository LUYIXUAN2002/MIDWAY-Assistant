import unittest
from item_tree import *
from offers import detect,describe
from souvenirs import picture

class TreeTest(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(len(INDEX),159)
        for i in INDEX:
            thumbnail(i).load()
            for parts in ROUTES.get(i,[]):
                for j in parts:
                    self.assertIn(j,INDEX)
                    self.assertIn(i,PARENTS[j])
        self.assertEqual(find('三元重戟'),find('TRIDENT'))
        self.assertIn([107,75],ROUTES[102])
        self.assertIn(102,PARENTS[75])
        self.assertIn(107,PARENTS[104])
        self.assertEqual(ROUTES[300],[[206,45]])
        self.assertIn(256,PARENTS[216])
        self.assertEqual(ROUTES[227][0].count(209),2)
    def test_cards(self):
        im=Image.new('RGB',(960,220),'black')
        self.assertFalse(detect(im,34))
        for x in (18,356,694):im.paste((160,120,80),(x,30,x+2,110))
        for x,i in [(177,115),(515,175)]:
            im.paste(picture(i).resize((60,60)),(x-30,41))
        self.assertEqual(detect(im,34),('cards',(115,175,None)))
        msg=describe(34,('cards',(173,115,0)),(22,))
        self.assertIn('54.0%',msg)
        self.assertIn('Legendary',msg)
        self.assertIn('43.6%',msg)
        self.assertIn('Owned',describe(34,('shop',(175,None)),(175,)))
