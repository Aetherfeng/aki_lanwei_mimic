"""Tiny invented fixtures test semantics, not a simulation or ICU data."""
import unittest
from itertools import product
from detection_audit import Obs, validate, thin, classify, summarize, DUAL


class TestRecordedOrder(unittest.TestCase):
    def test_tie_and_no_measurement_differ(self):
        self.assertEqual(classify((Obs("A",5,True),Obs("B",5,True))),"dual_tie")
        self.assertEqual(classify((Obs("A",5,False),)),
                         "A_measured_no_detection__B_not_measured")
        self.assertEqual(classify(()),"A_not_measured__B_not_measured")

    def test_thinning_flip_and_loss(self):
        # One negative early A means A's early positive drops when thinning.
        flipped=(Obs("A",1,False),Obs("A",2,True),Obs("A",11,True),Obs("B",3,True))
        lost=(Obs("A",1,False),Obs("A",2,True),Obs("B",3,True))
        self.assertEqual(classify(flipped),"A_before_B")
        self.assertEqual(classify(thin(flipped,10,0)),"B_before_A")
        self.assertNotIn(classify(thin(lost,10,0)),DUAL)
        res=summarize({"x":1,"y":0,"z":0},{"x":flipped,"y":lost},15,[(10,0)])
        g=res["grids"][0]
        self.assertEqual(g["cohort_n"],3)
        self.assertEqual(g["strict_order_flips"],1)
        self.assertEqual(g["dual_detection_losses"],1)
        self.assertEqual(sum(r["n"] for r in g["transitions"]),3)
        self.assertIsNone(g["native_strict_observed_rd"])

    def test_phase_boundary(self):
        obs=validate((Obs("A",0,False),Obs("A",5,True)),10)
        self.assertEqual(len(thin(obs,10,0)),1)
        self.assertEqual(len(thin(obs,10,5)),2)

    def test_exhaustive_deletion_invariants(self):
        # Every time/organ can be unmeasured, negative, or positive.
        configurations=0
        for fixture in product((None,False,True), repeat=6):
            obs=tuple(Obs(o,t,p) for (o,t),p in zip(product(("A","B"),range(3)),fixture) if p is not None)
            baseline=classify(obs)
            for w,phase in [(1,0),(2,0),(2,1),(3,0),(3,1),(3,2)]:
                subset=thin(obs,w,phase)
                self.assertTrue(set(subset).issubset(obs))
                if classify(subset) in DUAL:
                    self.assertIn(baseline,DUAL)
                if w==1:
                    self.assertEqual(classify(subset),baseline)
                configurations+=1
        self.assertEqual(configurations,4374)

    def test_input_validation(self):
        for bad in [(Obs("A",0,True),Obs("A",0,False)),(Obs("C",0,True),),(Obs("A",11,True),)]:
            with self.assertRaises(ValueError):
                validate(bad,10)
        with self.assertRaises(ValueError):
            summarize({"x":1},{"y":()},10,[(5,0)])
        with self.assertRaises(ValueError):
            summarize({"x":1},{},10,[(5,0),(5,0)])
        with self.assertRaises(ValueError):
            thin((),5,5)

    def test_rd_is_descriptive_and_ordered(self):
        a=(Obs("A",1,True),Obs("B",2,True))
        b=(Obs("B",1,True),Obs("A",2,True))
        result=summarize({"x":1,"y":0},{"x":a,"y":b},10,[(1,0)])
        g=result["grids"][0]
        self.assertEqual(g["native_strict_observed_rd"],"1")
        self.assertEqual(g["thinned_strict_observed_rd"],"1")

if __name__=="__main__":
    unittest.main(verbosity=2)
