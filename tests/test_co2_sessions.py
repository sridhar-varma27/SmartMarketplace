import random
import unittest

from src.session7_range_queries import FenwickTree, LazySegmentTree
from src.session8_persistent_catalogue import PersistentSegmentTree
from src.session9_suffix_array import DocumentSuffixIndex
from src.session10_suffix_automaton import SuffixAutomaton, DocumentAutomata
from src.session11_category_trees import HeavyLightDecomposition, DynamicForest
from src.session12_offline_queries import mo_distinct, block_distinct

class CO2SessionTests(unittest.TestCase):
    def test_range_structures_against_naive(self):
        rng=random.Random(7); values=[rng.randrange(-5,20) for _ in range(30)]
        bit=FenwickTree(values); seg=LazySegmentTree(values); naive=values[:]
        self.assertEqual(bit.range_sum(0,29),sum(naive))
        self.assertEqual(seg.range_sum(0,29),sum(naive))
        for _ in range(80):
            l=rng.randrange(len(naive)); r=rng.randrange(l,len(naive))
            if rng.random()<0.5:
                delta=rng.randrange(-4,5); seg.range_add(l,r,delta)
                for i in range(l,r+1): naive[i]+=delta; bit.add(i,delta)
            else:
                expected=sum(naive[l:r+1])
                self.assertEqual(bit.range_sum(l,r),expected)
                self.assertEqual(seg.range_sum(l,r),expected)
        self.assertEqual(bit.range_sum(3,2),0)
        self.assertEqual(seg.range_sum(3,2),0)
    def test_persistent_versions(self):
        tree=PersistentSegmentTree([2,4,6,8]); v1=tree.update(0,1,10); v2=tree.update(v1,3,1)
        self.assertEqual(tree.range_sum(0,0,3),20)
        self.assertEqual(tree.range_sum(v1,0,3),26)
        self.assertEqual(tree.range_sum(v2,0,3),19)
    def test_suffix_array_document_boundaries(self):
        index=DocumentSuffixIndex(["abcde","fghij"])
        self.assertEqual(index.search("abc"),[{"document":0,"offset":0}])
        self.assertEqual(index.search("ef"),[])
        self.assertEqual(index.search("xyz"),[])
    def test_suffix_automaton_membership(self):
        automaton=SuffixAutomaton("banana")
        self.assertTrue(automaton.contains("ana")); self.assertFalse(automaton.contains("band"))
        docs=DocumentAutomata(["abc","def"]); self.assertEqual(docs.search("cd"),[])
    def test_hld_and_cycle_rejection(self):
        g=[[1,2],[0,3],[0],[1]]
        hld=HeavyLightDecomposition(g,[1,2,3,4])
        self.assertEqual(hld.path_sum(3,2),10)
        forest=DynamicForest(3); self.assertTrue(forest.link(0,1)); self.assertTrue(forest.link(1,2))
        self.assertFalse(forest.link(2,0))
    def test_mo_and_blocks_against_naive(self):
        values=[1,2,1,3,2,4,4,1]; queries=[(0,3),(2,6),(1,7),(0,7)]
        answers,moves=mo_distinct(values,queries)
        expected=[len(set(values[l:r+1])) for l,r in queries]
        self.assertEqual(answers,expected)
        self.assertEqual([block_distinct(values,l,r) for l,r in queries],expected)
        self.assertGreaterEqual(moves,0)

if __name__=="__main__": unittest.main()
