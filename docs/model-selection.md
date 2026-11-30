# M2 model selection protocol

- Use the M1 split with seed 42 and its parcel manifest. Use five shuffled GroupKFold folds with seed 42 on development rows. Fit feature and target transformations inside each fold.
- Compare the median baseline, ordinary linear regression, a decision tree with maximum depth 4, 8 or 12, and an MLP with one hidden layer of 32 or 64 units. The MLP uses ReLU, Adam, early stopping disabled, 500 maximum iterations and standardized targets. Predictions return to USD before scoring.
- Rank settings by mean fold RMSE in USD. An exact tie favors linear regression, then tree, then MLP. Within a family, the smaller setting wins exact ties. Report MAE, R², fold RMSE standard deviation and cumulative fit time. A candidate must finish with finite metrics and predictions. Record convergence warnings.
- Refit the selected setting and baseline on all development rows. Evaluate these two fitted models on the test partition in a single run. Promotion eligibility requires the selected model to beat the baseline on mean fold RMSE and test RMSE, return finite nonnegative test predictions, and pass automated tests. Production promotion also requires explicit approval.

For a newly authorized dataset evaluation, run `python -m src.housepredict.training --data data/processed --output artifacts/m2 --code-revision <training-commit>` after preparing the dataset. The recorded M2 run already used this held-out partition. Use `dvc repro` to reproduce its development comparison.
