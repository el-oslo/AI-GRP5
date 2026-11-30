# 02 — Learning objectives

The agent implements the system but must leave educational explanations, notebooks and reproducible exercises so the student can understand and defend the work.

| Area                | Student should be able to explain or demonstrate                                    | Evidence                                |
|---------------------|-------------------------------------------------------------------------------------|-----------------------------------------|
| Supervised learning | Features, target, regression versus classification, inference versus training       | Intro notebook and README               |
| EDA                 | Missing values, distributions, outliers, categorical features and leakage           | Annotated EDA notebook                  |
| Preprocessing       | Imputation, one-hot encoding, scaling, why fitting on test data leaks information   | Pipeline walkthrough                    |
| Linear regression   | Coefficients, intercept, residuals and limitations                                  | Model notebook and residual plot        |
| Decision trees      | Splits, depth, leaves, overfitting and pruning controls                             | Tree visualization and depth experiment |
| Neural networks     | Dense layers, weights, activation, loss, optimization, epochs and convergence       | MLP notebook, loss curve if available   |
| Evaluation          | MAE, RMSE, R², baseline, cross-validation and generalization                        | Comparison report                       |
| Reproducibility     | Data versions, code versions, seeds and dependency locks                            | DVC reproduction demonstration          |
| Experiment tracking | Parameters, metrics, artifacts, registry and promotion                              | MLflow run comparison                   |
| Serving             | Serialization, request validation and consistent preprocessing                      | API example and tests                   |
| CI/CD               | Difference between training and deployment pipelines; immutable images and rollback | Workflow walkthrough                    |
| Monitoring          | Data quality, input/prediction drift, ground truth and retraining decisions         | Evidently reports and interpretation    |

## Required student exercises

1.  Change tree depth and explain validation versus training error.
2.  Compare linear regression with a median-price baseline and explain MAE in USD.
3.  Change MLP hidden-layer size and inspect convergence and validation results.
4.  Reproduce a DVC run and locate its MLflow metrics and dataset version.
5.  Send valid and invalid API requests and trace preprocessing to prediction.
6.  Generate a shifted input batch, inspect the drift report and explain why drift alone does not establish accuracy loss.
7.  Demonstrate rollback to a previous approved image/model version.

For every exercise provide commands, expected behavior (not invented numerical outcomes), actual results when run, and two or three comprehension questions. Explain tradeoffs rather than treating the neural network as automatically superior.
