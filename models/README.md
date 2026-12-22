# Model files

`save_enhanced_model.py` writes `enhanced_xgboost_pipeline.joblib`.
`evaluate_model.py` writes `metrics.json`.

In Docker, the dataloader writes both files to the `nyc311_models` volume and the backend reads them.
Every refresh regenerates both files. Neither is committed.
