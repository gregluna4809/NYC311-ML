# NYC311-ML Phase 1 Results

## Settings

| Setting | Value |
| --- | --- |
| SAMPLE_PER_DAY | 100 |
| REFETCH_DAYS | 30 |
| Window start | 2025-12-21 |
| Window end | 2026-12-20 |
| First run fetched days | 365 |
| First run elapsed | 5m 23.694s |
| Second run fetched days | 30 |
| Second run cached days | 335 |
| Second run elapsed | 28.715s |

## Baseline report output

```text
## Raw data

### A1. Records per day

| Measurement | Value |
| --- | --- |
| Raw records | 36500 |
| Distinct days | 365 |
| Minimum records per day | 100 |
| Median records per day | 100.0 |
| Maximum records per day | 100 |

### A2. Daily coverage

| Measurement | Value |
| --- | --- |
| Median earliest time | 00:11:09 |
| Median latest time | 23:50:08 |
| 95th percentile of latest time | 23:59:12.800000 |
| Days with a latest record after 01:00 | 365 |

### A3. Created hour

| Hour | Records | % of raw |
| --- | --- | --- |
| 00 | 1256 | 3.44% |
| 01 | 883 | 2.42% |
| 02 | 582 | 1.59% |
| 03 | 444 | 1.22% |
| 04 | 447 | 1.22% |
| 05 | 507 | 1.39% |
| 06 | 803 | 2.20% |
| 07 | 1355 | 3.71% |
| 08 | 1889 | 5.18% |
| 09 | 2166 | 5.93% |
| 10 | 2221 | 6.08% |
| 11 | 2216 | 6.07% |
| 12 | 2097 | 5.75% |
| 13 | 1975 | 5.41% |
| 14 | 1956 | 5.36% |
| 15 | 1924 | 5.27% |
| 16 | 1931 | 5.29% |
| 17 | 1733 | 4.75% |
| 18 | 1697 | 4.65% |
| 19 | 1675 | 4.59% |
| 20 | 1670 | 4.58% |
| 21 | 1751 | 4.80% |
| 22 | 1825 | 5.00% |
| 23 | 1497 | 4.10% |

### A4. Created at midnight

| Records | % of raw |
| --- | --- |
| 17 | 0.05% |

### A4. Top midnight agencies

| Agency | Records |
| --- | --- |
| DOT | 11 |
| DOHMH | 5 |
| DEP | 1 |

### A5. Missing closed date

| Records | % of raw |
| --- | --- |
| 1986 | 5.44% |

### A5. Missing closed date by status

| Status | Records | % of missing |
| --- | --- | --- |
| In Progress | 1345 | 67.72% |
| Open | 556 | 28.00% |
| Pending | 48 | 2.42% |
| Assigned | 24 | 1.21% |
| Started | 12 | 0.60% |
| Closed | 1 | 0.05% |

### A6. Missing closed date by created month

| Month | Missing | Records | % of month |
| --- | --- | --- | --- |
| 2025-12 | 20 | 1100 | 1.82% |
| 2026-01 | 47 | 3100 | 1.52% |
| 2026-02 | 109 | 2800 | 3.89% |
| 2026-03 | 91 | 3100 | 2.94% |
| 2026-04 | 102 | 3000 | 3.40% |
| 2026-05 | 95 | 3100 | 3.06% |
| 2026-06 | 99 | 3000 | 3.30% |
| 2026-07 | 135 | 3100 | 4.35% |
| 2026-08 | 125 | 3100 | 4.03% |
| 2026-09 | 162 | 3000 | 5.40% |
| 2026-10 | 199 | 3100 | 6.42% |
| 2026-11 | 316 | 3000 | 10.53% |
| 2026-12 | 486 | 2000 | 24.30% |

### A7. Closed before created

| Measurement | Records |
| --- | --- |
| Negative durations | 19 |

## Cleaned data

### B1. Record counts

| Measurement | Records |
| --- | --- |
| Cleaned records | 34495 |
| Removed records | 2005 |

### B2. Resolution categories

| Category | Records | % of cleaned |
| --- | --- | --- |
| Same Day | 20874 | 60.51% |
| Over 7 Days | 5811 | 16.85% |
| 1-3 Days | 4504 | 13.06% |
| 3-7 Days | 3306 | 9.58% |

### B3. Resolution duration buckets

| Duration | Records | % of cleaned |
| --- | --- | --- |
| Exactly 0 hours | 603 | 1.75% |
| Over 0 and up to 1 minute | 89 | 0.26% |
| Over 1 minute and up to 1 hour | 7094 | 20.57% |
| Over 1 hour and under 24 hours | 13088 | 37.94% |

### B4. Top agencies

| Value | Records |
| --- | --- |
| NYPD | 15904 |
| HPD | 7510 |
| DSNY | 3042 |
| DOT | 2504 |
| DEP | 2057 |
| DOB | 1093 |
| DPR | 880 |
| DOHMH | 674 |
| DHS | 475 |
| DCWP | 190 |

### B4. Top complaint types

| Value | Records |
| --- | --- |
| Illegal Parking | 5785 |
| Noise - Residential | 3592 |
| HEAT/HOT WATER | 2536 |
| Blocked Driveway | 1864 |
| Noise - Street/Sidewalk | 1648 |
| Street Condition | 1087 |
| UNSANITARY CONDITION | 1087 |
| PLUMBING | 690 |
| Abandoned Vehicle | 669 |
| Noise - Commercial | 633 |

### B4. Borough values

| Value | Records |
| --- | --- |
| BROOKLYN | 10850 |
| QUEENS | 8458 |
| BRONX | 7043 |
| MANHATTAN | 6700 |
| STATEN ISLAND | 1415 |
| Unspecified | 29 |

### B5. Monthly resolution time

| Month | Average resolution hours | Records |
| --- | --- | --- |
| 2025-12 | 191.17 | 1080 |
| 2026-01 | 206.23 | 3053 |
| 2026-02 | 204.57 | 2690 |
| 2026-03 | 178.57 | 3009 |
| 2026-04 | 161.22 | 2898 |
| 2026-05 | 154.69 | 3005 |
| 2026-06 | 143.80 | 2899 |
| 2026-07 | 183.83 | 2965 |
| 2026-08 | 147.82 | 2971 |
| 2026-09 | 130.49 | 2835 |
| 2026-10 | 98.82 | 2898 |
| 2026-11 | 71.04 | 2680 |
| 2026-12 | 31.73 | 1512 |

```

## Enhanced XGBoost output

```text
Accuracy: 0.7743

Classification Report:
              precision    recall  f1-score   support

    1-3 Days       0.51      0.50      0.51       901
    3-7 Days       0.44      0.15      0.23       661
 Over 7 Days       0.62      0.84      0.71      1162
    Same Day       0.91      0.91      0.91      4175

    accuracy                           0.77      6899
   macro avg       0.62      0.60      0.59      6899
weighted avg       0.76      0.77      0.76      6899

Confusion Matrix:
[[ 447   62  196  196]
 [ 168  102  300   91]
 [  36   41  978  107]
 [ 218   29  113 3815]]

Top feature importances:
1. agency_NYPD: 0.379127
2. agency_HPD: 0.060917
3. complaint_type_HEAT/HOT WATER: 0.054387
4. agency_DHS: 0.037111
5. agency_DSNY: 0.032381
6. agency_DEP: 0.022422
7. complaint_type_Heat/Hot Water: 0.021150
8. complaint_type_Vendor Enforcement: 0.020045
9. complaint_type_Graffiti: 0.017428
10. complaint_type_Traffic Signal Condition: 0.017248
11. complaint_type_Street Condition: 0.012684
12. complaint_type_Noise: 0.010304
13. complaint_type_For Hire Vehicle Complaint: 0.009662
14. complaint_type_Indoor Air Quality: 0.009490
15. complaint_type_Food Establishment: 0.009296
16. complaint_type_Water System: 0.007090
17. complaint_type_Street Light Condition: 0.006175
18. complaint_type_Smoking or Vaping: 0.005964
19. complaint_type_Building/Use: 0.005836
20. complaint_type_Snow or Ice: 0.005395

Accuracy comparison:
- Majority Class Baseline: 0.6052
- Logistic Regression: 0.7669
- Original XGBoost: 0.7672
- Enhanced XGBoost: 0.7743
```

## Phase 0 comparison

| Measurement | Phase 0 | Phase 1 |
| --- | --- | --- |
| Raw records | 18300 | 36500 |
| Share in hour 00 | 100.00% | 3.44% |
| Days with a record after 01:00 | 0 | 365 |
| Exactly midnight (count / %) | 743 / 4.06% | 17 / 0.05% |
| Missing closed date (count / %) | 640 / 3.50% | 1986 / 5.44% |
| Majority Class Baseline accuracy | 0.7639 | 0.6052 |
| Enhanced XGBoost accuracy | 0.8576 | 0.7743 |
| 1-3 Days recall | 0.52 | 0.50 |
| 3-7 Days recall | 0.23 | 0.15 |
| Over 7 Days recall | 0.80 | 0.84 |
| Same Day recall | 0.95 | 0.91 |

## Hourly distribution

| Hour | Full population records | Full population % | Sample records | Sample % |
| --- | --- | --- | --- | --- |
| 00 | 132926 | 3.33% | 1256 | 3.44% |
| 01 | 90447 | 2.27% | 883 | 2.42% |
| 02 | 60786 | 1.52% | 582 | 1.59% |
| 03 | 47209 | 1.18% | 444 | 1.22% |
| 04 | 45707 | 1.15% | 447 | 1.22% |
| 05 | 55253 | 1.39% | 507 | 1.39% |
| 06 | 87515 | 2.20% | 803 | 2.20% |
| 07 | 152549 | 3.83% | 1355 | 3.71% |
| 08 | 210839 | 5.29% | 1889 | 5.18% |
| 09 | 239374 | 6.01% | 2166 | 5.93% |
| 10 | 242519 | 6.08% | 2221 | 6.08% |
| 11 | 239594 | 6.01% | 2216 | 6.07% |
| 12 | 228907 | 5.74% | 2097 | 5.75% |
| 13 | 222537 | 5.58% | 1975 | 5.41% |
| 14 | 218303 | 5.48% | 1956 | 5.36% |
| 15 | 213989 | 5.37% | 1924 | 5.27% |
| 16 | 206285 | 5.18% | 1931 | 5.29% |
| 17 | 194907 | 4.89% | 1733 | 4.75% |
| 18 | 184872 | 4.64% | 1697 | 4.65% |
| 19 | 182435 | 4.58% | 1675 | 4.59% |
| 20 | 183223 | 4.60% | 1670 | 4.58% |
| 21 | 191845 | 4.81% | 1751 | 4.80% |
| 22 | 194201 | 4.87% | 1825 | 5.00% |
| 23 | 159806 | 4.01% | 1497 | 4.10% |

| Measurement | Value |
| --- | --- |
| Full population records | 3986028 |
| Sample records | 36500 |
| Maximum absolute hourly difference (percentage points) | 0.172 |
