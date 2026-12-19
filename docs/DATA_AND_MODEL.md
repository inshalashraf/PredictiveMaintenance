# Data and model notes

## Features
- Temperature in degrees Celsius
- Vibration in mm/s
- Cumulative operating hours
- Days since last service

## Demonstration model
The API trains a reproducible Random Forest classifier at startup using synthetic telemetry. Labels are sampled from a constructed risk function. This exercises model training, serving, and UI workflows; it is not a substitute for observed failure labels.

## Evaluation before real use
Use time-aware train/validation/test splits to avoid leakage. Evaluate precision, recall, PR-AUC, ROC-AUC, calibration, false-negative rate, and performance by machine family. Agree risk thresholds and missed-failure costs with maintenance engineers. Monitor drift and retrain under version control. Demo accuracy does not establish plant reliability.
