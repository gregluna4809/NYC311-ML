# NYC311-ML Phase 0 Baseline

## Snapshot

| Field | Value |
| --- | --- |
| Tag | `v1-baseline` |
| Commit | `ac4ceebb3fbf5994216ea5311355f43334a9031c` |
| Download start date | 2025-12-21 |
| Download end date | 2026-12-21 |
| Run date | 2026-12-21 |

## Raw data

### A1. Records per day

| Measurement | Value |
| --- | --- |
| Raw records | 18300 |
| Distinct days | 366 |
| Minimum records per day | 50 |
| Median records per day | 50.0 |
| Maximum records per day | 50 |

### A2. Daily coverage

| Measurement | Value |
| --- | --- |
| Median earliest time | 00:00:00 |
| Median latest time | 00:07:34 |
| 95th percentile of latest time | 00:11:50 |
| Days with a latest record after 01:00 | 0 |

### A3. Created hour

| Hour | Records | % of raw |
| --- | --- | --- |
| 00 | 18300 | 100.00% |
| 01 | 0 | 0.00% |
| 02 | 0 | 0.00% |
| 03 | 0 | 0.00% |
| 04 | 0 | 0.00% |
| 05 | 0 | 0.00% |
| 06 | 0 | 0.00% |
| 07 | 0 | 0.00% |
| 08 | 0 | 0.00% |
| 09 | 0 | 0.00% |
| 10 | 0 | 0.00% |
| 11 | 0 | 0.00% |
| 12 | 0 | 0.00% |
| 13 | 0 | 0.00% |
| 14 | 0 | 0.00% |
| 15 | 0 | 0.00% |
| 16 | 0 | 0.00% |
| 17 | 0 | 0.00% |
| 18 | 0 | 0.00% |
| 19 | 0 | 0.00% |
| 20 | 0 | 0.00% |
| 21 | 0 | 0.00% |
| 22 | 0 | 0.00% |
| 23 | 0 | 0.00% |

### A4. Created at midnight

| Records | % of raw |
| --- | --- |
| 743 | 4.06% |

### A4. Top midnight agencies

| Agency | Records |
| --- | --- |
| DOHMH | 554 |
| DOT | 102 |
| DEP | 45 |
| NYPD | 36 |
| DSNY | 3 |
| HPD | 2 |
| DOB | 1 |

### A5. Missing closed date

| Records | % of raw |
| --- | --- |
| 640 | 3.50% |

### A5. Missing closed date by status

| Status | Records | % of missing |
| --- | --- | --- |
| In Progress | 467 | 72.97% |
| Open | 150 | 23.44% |
| Assigned | 15 | 2.34% |
| Pending | 8 | 1.25% |

### A6. Missing closed date by created month

| Month | Missing | Records | % of month |
| --- | --- | --- | --- |
| 2025-12 | 0 | 550 | 0.00% |
| 2026-01 | 16 | 1550 | 1.03% |
| 2026-02 | 23 | 1400 | 1.64% |
| 2026-03 | 18 | 1550 | 1.16% |
| 2026-04 | 23 | 1500 | 1.53% |
| 2026-05 | 27 | 1550 | 1.74% |
| 2026-06 | 43 | 1500 | 2.87% |
| 2026-07 | 30 | 1550 | 1.94% |
| 2026-08 | 41 | 1550 | 2.65% |
| 2026-09 | 30 | 1500 | 2.00% |
| 2026-10 | 41 | 1550 | 2.65% |
| 2026-11 | 146 | 1500 | 9.73% |
| 2026-12 | 202 | 1050 | 19.24% |

### A7. Closed before created

| Measurement | Records |
| --- | --- |
| Negative durations | 2 |

## Cleaned data

### B1. Record counts

| Measurement | Records |
| --- | --- |
| Cleaned records | 17658 |
| Removed records | 642 |

### B2. Resolution categories

| Category | Records | % of cleaned |
| --- | --- | --- |
| Same Day | 13490 | 76.40% |
| Over 7 Days | 1667 | 9.44% |
| 1-3 Days | 1598 | 9.05% |
| 3-7 Days | 903 | 5.11% |

### B3. Resolution duration buckets

| Duration | Records | % of cleaned |
| --- | --- | --- |
| Exactly 0 hours | 203 | 1.15% |
| Over 0 and up to 1 minute | 93 | 0.53% |
| Over 1 minute and up to 1 hour | 5516 | 31.24% |
| Over 1 hour and under 24 hours | 7678 | 43.48% |

### B4. Top agencies

| Value | Records |
| --- | --- |
| NYPD | 11944 |
| HPD | 2377 |
| DOHMH | 773 |
| DEP | 717 |
| DOT | 677 |
| DSNY | 517 |
| DOB | 266 |
| DPR | 188 |
| DHS | 90 |
| TLC | 53 |

### B4. Top complaint types

| Value | Records |
| --- | --- |
| Noise - Residential | 4148 |
| Illegal Parking | 2655 |
| Noise - Street/Sidewalk | 2042 |
| HEAT/HOT WATER | 1181 |
| Noise - Commercial | 1038 |
| Blocked Driveway | 898 |
| Food Poisoning | 557 |
| Noise - Vehicle | 468 |
| Noise | 425 |
| UNSANITARY CONDITION | 299 |

### B4. Borough values

| Value | Records |
| --- | --- |
| BROOKLYN | 5403 |
| QUEENS | 4226 |
| MANHATTAN | 3810 |
| BRONX | 3659 |
| STATEN ISLAND | 544 |
| Unspecified | 16 |

### B5. Monthly resolution time

| Month | Average resolution hours | Records |
| --- | --- | --- |
| 2025-12 | 233.93 | 550 |
| 2026-01 | 161.93 | 1534 |
| 2026-02 | 166.89 | 1377 |
| 2026-03 | 105.20 | 1532 |
| 2026-04 | 98.79 | 1477 |
| 2026-05 | 66.74 | 1523 |
| 2026-06 | 69.26 | 1457 |
| 2026-07 | 85.56 | 1520 |
| 2026-08 | 71.09 | 1509 |
| 2026-09 | 57.23 | 1470 |
| 2026-10 | 58.35 | 1509 |
| 2026-11 | 45.61 | 1352 |
| 2026-12 | 23.91 | 848 |


## Current model

```
Accuracy: 0.8576

Classification Report:
              precision    recall  f1-score   support

    1-3 Days       0.54      0.52      0.53       320
    3-7 Days       0.48      0.23      0.31       181
 Over 7 Days       0.59      0.80      0.68       333
    Same Day       0.95      0.95      0.95      2698

    accuracy                           0.86      3532
   macro avg       0.64      0.62      0.62      3532
weighted avg       0.86      0.86      0.85      3532

Confusion Matrix:
[[ 166   26   56   72]
 [  50   41   66   24]
 [  19    7  267   40]
 [  72   11   60 2555]]

Top feature importances:
1. agency_NYPD: 0.466587
2. complaint_type_HEAT/HOT WATER: 0.047746
3. complaint_type_Traffic Signal Condition: 0.025499
4. complaint_type_Heat/Hot Water: 0.024690
5. agency_DSNY: 0.022722
6. agency_DEP: 0.021878
7. agency_HPD: 0.020771
8. agency_DOB: 0.016896
9. agency_DHS: 0.014097
10. agency_DOHMH: 0.013992
11. complaint_type_Street Light Condition: 0.013235
12. complaint_type_Food Poisoning: 0.012996
13. complaint_type_Street Condition: 0.009675
14. complaint_type_Taxi Complaint: 0.008961
15. complaint_type_Indoor Air Quality: 0.008595
16. complaint_type_Homeless Person Assistance: 0.006386
17. complaint_type_Food Establishment: 0.006249
18. complaint_type_Outdoor Dining: 0.005638
19. complaint_type_Snow or Ice: 0.005588
20. complaint_type_UNSANITARY CONDITION: 0.005430

Accuracy comparison:
- Majority Class Baseline: 0.7639
- Logistic Regression: 0.8423
- Original XGBoost: 0.8417
- Enhanced XGBoost: 0.8576
```

## How to reproduce

```bash
git tag -a v1-baseline -m "Before data and evaluation fixes"
git rev-parse 'v1-baseline^{}'
python3 -m venv /tmp/nyc311-phase0-env
/tmp/nyc311-phase0-env/bin/pip install -r scripts/requirements.txt -r requirements.txt
. ./.env && export NYC_OPENDATA_APP_TOKEN && PYTHONUNBUFFERED=1 /tmp/nyc311-phase0-env/bin/python scripts/download_sample.py
/tmp/nyc311-phase0-env/bin/python scripts/clean_dataset.py
git status --short --ignored -- data/raw/311_sample.json data/processed/311_cleaned.json
/tmp/nyc311-phase0-env/bin/python scripts/baseline_report.py
/tmp/nyc311-phase0-env/bin/python scripts/train_xgboost_enhanced.py 2>&1
git status --short
```
