# Ames Housing model comparison

The 64-unit MLP had the lowest mean development RMSE across five parcel-aware folds. It learned from 2,344 development rows and was evaluated once on the 586 held-out rows alongside the median-price baseline. The baseline predicts the median price from its training data for every house.

| Candidate | Mean CV RMSE | RMSE standard deviation | Mean CV MAE | Mean CV R² | Fit seconds |
|---|---:|---:|---:|---:|---:|
| Median baseline | $83,149 | $5,543 | $56,594 | −0.067 | 0.05 |
| Linear regression | $35,143 | $3,858 | $21,537 | 0.806 | 0.14 |
| Tree, depth 4 | $39,644 | $2,536 | $27,917 | 0.755 | 0.10 |
| Tree, depth 8 | $35,476 | $2,683 | $23,317 | 0.804 | 0.12 |
| Tree, depth 12 | $39,249 | $3,304 | $24,342 | 0.759 | 0.13 |
| MLP, 32 units | $27,941 | $1,773 | $18,978 | 0.877 | 13.25 |
| MLP, 64 units | $27,528 | $1,288 | $18,802 | 0.881 | 10.65 |

![Development RMSE by candidate with fold standard deviation](m2-cv-rmse.png)

| Held-out model | RMSE | MAE | R² |
|---|---:|---:|---:|
| Median baseline | $79,002 | $54,002 | −0.070 |
| MLP, 64 units | $23,648 | $17,114 | 0.904 |

MAE is the average absolute price error. RMSE penalizes larger errors more heavily. R² compares squared prediction errors with the error from predicting the evaluation set's mean price. The selected model and baseline returned finite, nonnegative test predictions. The MLP produced no convergence warnings across the five folds or during refit.

Linear regression learns an additive relationship between the inputs and price. A tree makes successive splits on feature values. On these folds, depth 8 performed better than depth 12, illustrating how extra depth can hurt generalization. The MLP learns nonlinear relationships by updating weights to reduce loss. Standardizing sale prices helps its optimizer work with values on a smaller numeric scale. The pipeline converts predictions back to USD before calculating errors.

The candidate meets the recorded numerical and automated test criteria. Production promotion is pending explicit approval. The comparison is based on historical Ames sales and estimates performance on a random parcel split from that dataset.

Training revision is `9c53592be4fa3f97aeb7219938a11d6498d6ae40`. The local `artifacts/m2/manifest.json` contains exact fold scores and dependency versions. The verified candidate SHA-256 is `3e1f1d4de9841f2e15c6179d89f68ada19bccc1dbaca524abd41d7345654a1b8`.
