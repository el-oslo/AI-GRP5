import numpy as np
import pandas as pd

from housepredict.training import FEATURES, candidates, evaluate


def test_candidates_return_finite_usd_predictions():
    features = pd.DataFrame({name: np.arange(40) + 1 for name in FEATURES})
    features["Neighborhood"] = "NAmes"
    observations = features.assign(SalePrice=np.arange(40) * 500 + 100_000)
    for name, estimator in candidates():
        estimator.fit(features, observations["SalePrice"])
        metrics = evaluate(estimator, observations)
        assert metrics["nonnegative_predictions"], name
        assert metrics["rmse"] < 25_000, name
