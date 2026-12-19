"""Deterministic shuffle regressions. No screenshots or game data required."""
import unittest
from unittest.mock import patch
import numpy as np
from engine import Session
from grid import close_calls, edges, maps, solve
from tracker import Watch, shape

def trial(seed,pairs,block=False):
    rng=np.random.default_rng(seed)
    p=shape(450,125,1,True).astype(float)
    perm=np.arange(24)
    for i,j in edges[rng.permutation(len(edges))]:
        if perm[i]==i and perm[j]==j:
            perm[i],perm[j]=j,i
            if (perm!=np.arange(24)).sum()>=pairs*2:break
    def frame(t):
        im=np.zeros((506,900,3),'B')
        delta=p[perm]-p
        perp=np.column_stack([-delta[:,1],delta[:,0]])
        for x,y in np.rint(p+t*delta+.19*np.sin(t*np.pi)*perp).astype(int):
            im[y-10:y+11,x-14:x+15]=[181,149,119]
            im[y-5:y+5,x-4:x+4]=[78,44,41]
        if block:
            x,y=p[np.flatnonzero(perm!=np.arange(24))[0]].astype(int)
            im[y-23:y+24,x-24:x+24]=[100,64,54]
            im[y-38:y-34,x-20:x+20]=[110,185,10]
            im[y-33:y-29,x-20:x+20]=[40,75,202]
        return im
    w=Watch();im=frame(0)
    w.lock(im,maps(im),p.copy(),0)
    for n,t in enumerate(np.linspace(0,1,13)):w.follow(frame(t),n/25)
    return (perm==w.order).sum(),((perm!=w.order)&~w.doubt[w.order]).sum(),w.waves


class ShuffleTests(unittest.TestCase):
    def test_small_waves(self):
        for pairs in (1,2):
            for seed in (0,1,2):
                self.assertEqual(trial(seed,pairs),(24,0,1))

    def test_alternative_assignment(self):
        s=np.zeros(len(edges))
        s[(edges[:,0]==0)&(edges[:,1]==1)]=60
        s[(edges[:,0]==1)&(edges[:,1]==2)]=57
        self.assertEqual(np.flatnonzero(close_calls(s,solve(s))).tolist(),[0,1,2])

    def test_paused_and_still(self):
        sess=Session()
        im=np.zeros((506,900,3),'B')+40
        w=sess.watch
        w.lock(im,maps(im),shape(450,125,1,True).astype(float),0.)
        sess.last=im[:,:,1].copy()
        sess.reference=w.slots.astype(int)
        with patch('engine.pause_score',return_value=.9):
            for i in range(1,6):
                sess.process(im+i,i)
        self.assertTrue(sess.paused)
        for i in range(6,12):
            sess.process(im,i)
        self.assertTrue(sess.still)
        self.assertEqual(sess.n,0)
        self.assertEqual(w.waves,0)
        np.testing.assert_array_equal(w.order,np.arange(24))

    def test_begin_freezes_and_excludes_uncertain_gold(self):
        s=Session()
        w=s.watch
        im=np.zeros((506,900,3),'B')+40
        w.lock(im,maps(im),shape(450,125,1,True).astype(float),0.)
        w.moved=True
        w.rewards=[(None,'goldB',False)]*2+[(None,'book',False)]*22
        w.doubt[0]=True
        with patch('engine.begin',return_value=True):
            msg=s.process(im,2)
        self.assertIn('row 1 column 2',msg)
        self.assertNotIn('row 1 column 1',msg)
        self.assertTrue(s.finished)
        self.assertIsNone(s.process(im,3))
        self.assertEqual(w.result,1)

def benchmark():
    """Count all destinations, including stationary slots, against known swaps."""
    results=[]
    for pairs in (1,2,4,8,10):
        for blocked in (False,True):
            scores=[trial(seed,pairs,blocked) for seed in range(100,106)]
            results.extend(scores)
            print(pairs,blocked,np.sum(scores,axis=0))
    print('Correct / unflagged errors / waves • 正确位置 / 未标记错误 / 轮数',np.sum(results,axis=0))

if __name__=='__main__':
    benchmark()

class CrossCheckTests(unittest.TestCase):
    def check(self, occupied=(), blocked=(0,2), movers=(1,), travel=.95):
        from grid import cross_check
        hidden=np.isin(np.arange(24),blocked)
        moved=np.isin(np.arange(24),movers)
        values=np.ones(len(edges))
        chosen=[k for k,e in enumerate(edges) if tuple(e) in occupied]
        extra=cross_check(-5*values,chosen,hidden,moved,travel*values,18*values)
        return [tuple(e) for e in edges[extra]]

    def test_claimed_neighbors_are_eliminated(self):
        self.assertEqual(self.check(occupied=((2,3),)),[(0,1)])
    def test_two_possible_neighbors(self):
        self.assertEqual(self.check(),[])
    def test_two_movers_one_hidden_slot(self):
        self.assertEqual(self.check(blocked=(1,),movers=(0,2)),[])
    def test_no_evidence(self):
        self.assertEqual(self.check(blocked=(0,),travel=.1),[])
    def test_stationary_boxes_cannot_fill_gaps(self):
        self.assertEqual(self.check(blocked=()),[])
