"""Guard the one-sided comparison's safety semantics and split independence."""
import unittest
from unittest.mock import patch
import numpy as np
from sklearn.dummy import DummyClassifier
from experiments.low_fnr import minimum_positives, low_fnr_auc, ranking_score, run
from experiments.threshold_validation import conservative_threshold

class TestLowFNR(unittest.TestCase):
    def test_minimum_calibration(self):
        for target,expected in [(.95,59),(.97,99),(.99,299)]:
            self.assertEqual(minimum_positives(target), expected)
            self.assertEqual(conservative_threshold(np.linspace(.1,.9,expected-1),target)["rank"],0)
            self.assertGreater(conservative_threshold(np.linspace(.1,.9,expected),target)["rank"],0)

    def test_partial_auc_orientation(self):
        y=np.r_[np.zeros(40,dtype=int),np.ones(40,dtype=int)]
        self.assertEqual(low_fnr_auc(y,y.astype(float)),1.)
        self.assertLess(low_fnr_auc(y,1-y.astype(float)),.5)

    def test_scores_and_selection_isolation(self):
        x=np.arange(60,dtype=float).reshape(-1,1)
        y=np.tile([0,1],30)
        self.assertEqual(ranking_score(DummyClassifier(strategy="prior").fit(x,y), x).shape,(60,))
        seen=[]
        def selection(a,b,seed):
            seen.append(set(a[:,0].astype(int)))
            return "dummy",DummyClassifier(strategy="prior").fit(a,b),{"dummy":.5}
        with patch("experiments.low_fnr.load_sklearn_wdbc",return_value=(x,y,["x"],{"test":"synthetic"})),patch("experiments.low_fnr.choose_model",side_effect=selection):
            result=run(1,3)
        self.assertEqual(len(seen),3)
        for fit, receipt in zip(seen,result["per_repeat"][0]["folds"]):
            self.assertEqual(len(fit),receipt["fit_count"])
            self.assertEqual(receipt["fit_count"]+receipt["calibration_count"]+receipt["test_count"],60)
            self.assertEqual(receipt["thresholds"]["selected_low_fnr"]["0.99"]["rank"],0)
        self.assertEqual(result["summary"]["0.99"]["selected_low_fnr"]["mean_specificity"],0.)
        self.assertEqual(result["summary"]["0.99"]["selected_low_fnr"]["mean_sensitivity"],1.)

    def test_invalid_inputs(self):
        for target in (0,1,float("nan")):
            with self.assertRaises(ValueError):
                minimum_positives(target)
        with self.assertRaises(ValueError):
            run(0,5)

if __name__=="__main__":
    unittest.main()
