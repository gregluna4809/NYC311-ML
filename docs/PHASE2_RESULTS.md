# NYC311-ML Phase 2 Results

## Settings

| Setting | Value |
| --- | --- |
| SAMPLE_PER_DAY | 100 |
| REFETCH_DAYS | 30 |
| Window start | 2025-12-22 |
| Window end | 2026-12-21 |

## New York dates

| UTC | new_york_today |
| --- | --- |
| 2026-12-22T01:30:00Z | 2026-12-21 |
| 2026-12-22T15:00:00Z | 2026-12-22 |

## Downloads

| Run | Fetched days | Cached days | Elapsed seconds |
| --- | --- | --- | --- |
| 1 | 30 | 335 | 58.114 |
| 2 | 31 | 334 | 48.040 |

| Day | Before truncation | After truncation | Fetched | Restored sample | Total records |
| --- | --- | --- | --- | --- | --- |
| 2026-01-15 | 100 | 50 | 1 | 100 | 10018 |

## clean_dataset.py

```text
Original record count: 36500
Records removed: 674
Cleaned record count: 35826
Category distribution:
- Same Day: 20563
- 1-3 Days: 4428
- Over 7 Days: 7539
- 3-7 Days: 3296
Dropped missing or unreadable created date: 0
Dropped too new: 656
Dropped negative duration: 18
Dropped closed after snapshot: 0
Kept open labeled Over 7 Days: 1740
Kept instant closures flagged: 679
Complaint type values merged: 7452
General: GENERAL (362), General (43)
Elevator: Elevator (218), ELEVATOR (18)
Heat/Hot Water: HEAT/HOT WATER (2684), Heat/Hot Water (345)
Plumbing: PLUMBING (734), Plumbing (107)
Unsanitary Condition: UNSANITARY CONDITION (1170), Unsanitary Condition (129)
Water Leak: WATER LEAK (427), Water Leak (55)
Appliance: APPLIANCE (253), Appliance (24)
Electric: ELECTRIC (299), Electric (37)
Paint/Plaster: PAINT/PLASTER (644), Paint/Plaster (67)
Flooring/Stairs: FLOORING/STAIRS (247), Flooring/Stairs (24)
Door/Window: DOOR/WINDOW (464), Door/Window (40)
Safety: SAFETY (136), Safety (12)
Outside Building: OUTSIDE BUILDING (14), Outside Building (4)
```

## baseline_report.py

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
| Median earliest time | 00:11:04 |
| Median latest time | 23:50:00 |
| 95th percentile of latest time | 23:59:12.800000 |
| Days with a latest record after 01:00 | 365 |

### A3. Created hour

| Hour | Records | % of raw |
| --- | --- | --- |
| 00 | 1310 | 3.59% |
| 01 | 920 | 2.52% |
| 02 | 581 | 1.59% |
| 03 | 441 | 1.21% |
| 04 | 447 | 1.22% |
| 05 | 507 | 1.39% |
| 06 | 800 | 2.19% |
| 07 | 1352 | 3.70% |
| 08 | 1883 | 5.16% |
| 09 | 2164 | 5.93% |
| 10 | 2219 | 6.08% |
| 11 | 2211 | 6.06% |
| 12 | 2093 | 5.73% |
| 13 | 1970 | 5.40% |
| 14 | 1950 | 5.34% |
| 15 | 1915 | 5.25% |
| 16 | 1926 | 5.28% |
| 17 | 1731 | 4.74% |
| 18 | 1693 | 4.64% |
| 19 | 1666 | 4.56% |
| 20 | 1665 | 4.56% |
| 21 | 1748 | 4.79% |
| 22 | 1819 | 4.98% |
| 23 | 1489 | 4.08% |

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
| 2058 | 5.64% |

### A5. Missing closed date by status

| Status | Records | % of missing |
| --- | --- | --- |
| In Progress | 1419 | 68.95% |
| Open | 555 | 26.97% |
| Pending | 47 | 2.28% |
| Assigned | 24 | 1.17% |
| Started | 12 | 0.58% |
| Closed | 1 | 0.05% |

### A6. Missing closed date by created month

| Month | Missing | Records | % of month |
| --- | --- | --- | --- |
| 2025-12 | 15 | 1000 | 1.50% |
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
| 2026-12 | 563 | 2100 | 26.81% |

### A7. Closed before created

| Measurement | Records |
| --- | --- |
| Negative durations | 19 |

## Cleaned data

### B1. Record counts

| Measurement | Records |
| --- | --- |
| Cleaned records | 35826 |
| Removed records | 674 |

### B2. Resolution categories

| Category | Records | % of cleaned |
| --- | --- | --- |
| Same Day | 20563 | 57.40% |
| Over 7 Days | 7539 | 21.04% |
| 1-3 Days | 4428 | 12.36% |
| 3-7 Days | 3296 | 9.20% |

### B3. Resolution duration buckets

| Duration | Records | % of cleaned |
| --- | --- | --- |
| Exactly 0 hours | 590 | 1.65% |
| Over 0 and up to 1 minute | 89 | 0.25% |
| Over 1 minute and up to 1 hour | 6993 | 19.52% |
| Over 1 hour and under 24 hours | 12891 | 35.98% |

### B4. Top agencies

| Value | Records |
| --- | --- |
| NYPD | 15662 |
| HPD | 8079 |
| DSNY | 3063 |
| DOT | 2653 |
| DEP | 2089 |
| DPR | 1288 |
| DOB | 1078 |
| DOHMH | 759 |
| DHS | 483 |
| TLC | 339 |

### B4. Top complaint types

| Value | Records |
| --- | --- |
| Illegal Parking | 5675 |
| Noise - Residential | 3538 |
| Heat/Hot Water | 2902 |
| Blocked Driveway | 1838 |
| Noise - Street/Sidewalk | 1638 |
| Unsanitary Condition | 1278 |
| Street Condition | 1158 |
| Plumbing | 823 |
| Paint/Plaster | 695 |
| Abandoned Vehicle | 655 |

### B4. Borough values

| Value | Records |
| --- | --- |
| BROOKLYN | 11210 |
| QUEENS | 8804 |
| BRONX | 7255 |
| MANHATTAN | 7050 |
| STATEN ISLAND | 1468 |
| Unspecified | 39 |

### B5. Monthly resolution time

| Month | Average resolution hours | Records |
| --- | --- | --- |
| 2025-12 | 187.51 | 1000 |
| 2026-01 | 206.23 | 3100 |
| 2026-02 | 204.57 | 2799 |
| 2026-03 | 178.57 | 3100 |
| 2026-04 | 161.22 | 3000 |
| 2026-05 | 154.69 | 3100 |
| 2026-06 | 143.80 | 2998 |
| 2026-07 | 183.83 | 3100 |
| 2026-08 | 147.82 | 3096 |
| 2026-09 | 130.49 | 2997 |
| 2026-10 | 98.82 | 3097 |
| 2026-11 | 71.04 | 2996 |
| 2026-12 | 36.78 | 1443 |

```

## phase2_report.py

```text
### Monthly trend

| Month | Records | Open | Average closed hours | % closed within 7 days |
| --- | --- | --- | --- | --- |
| 2025-12 | 1000 | 15 | 187.51 | 83.8% |
| 2026-01 | 3100 | 47 | 206.23 | 82.3% |
| 2026-02 | 2799 | 109 | 204.57 | 80.2% |
| 2026-03 | 3100 | 91 | 178.57 | 79.9% |
| 2026-04 | 3000 | 102 | 161.22 | 78.8% |
| 2026-05 | 3100 | 95 | 154.69 | 80.5% |
| 2026-06 | 2998 | 99 | 143.80 | 80.8% |
| 2026-07 | 3100 | 135 | 183.83 | 76.1% |
| 2026-08 | 3096 | 125 | 147.82 | 75.6% |
| 2026-09 | 2997 | 162 | 130.49 | 76.3% |
| 2026-10 | 3097 | 199 | 98.82 | 78.4% |
| 2026-11 | 2996 | 316 | 71.04 | 78.2% |
| 2026-12 | 1443 | 245 | 36.78 | 78.9% |

### Instant closures by agency

| Agency | Instant closures | % of group |
| --- | --- | --- |
| DOT | 260 | 9.80% |
| DEP | 160 | 7.66% |
| DOB | 156 | 14.47% |
| DOHMH | 52 | 6.85% |
| NYPD | 36 | 0.23% |
| HPD | 12 | 0.15% |
| DPR | 3 | 0.23% |
| DCWP | 0 | 0.00% |
| DHS | 0 | 0.00% |
| DOE | 0 | 0.00% |

### Instant closures by complaint type

| Complaint type | Instant closures | % of group |
| --- | --- | --- |
| Street Condition | 187 | 16.15% |
| Water System | 119 | 23.56% |
| General Construction/Plumbing | 77 | 19.49% |
| Traffic Signal Condition | 67 | 12.18% |
| Rodent | 37 | 15.48% |
| Building/Use | 36 | 14.75% |
| Water Maintenance | 36 | 12.16% |
| Real Time Enforcement | 18 | 31.03% |
| Illegal Parking | 14 | 0.25% |
| General | 12 | 3.03% |

### Categories

| Category | Records | % of cleaned | Open |
| --- | --- | --- | --- |
| 1-3 Days | 4428 | 12.36% | 0 |
| 3-7 Days | 3296 | 9.20% | 0 |
| Over 7 Days | 7539 | 21.04% | 1740 |
| Same Day | 20563 | 57.40% | 0 |

```

## train_xgboost_enhanced.py

```text
Accuracy: 0.7647

Classification Report:
              precision    recall  f1-score   support

    1-3 Days       0.45      0.50      0.47       886
    3-7 Days       0.36      0.14      0.20       659
 Over 7 Days       0.67      0.83      0.74      1508
    Same Day       0.91      0.90      0.90      4113

    accuracy                           0.76      7166
   macro avg       0.60      0.59      0.58      7166
weighted avg       0.75      0.76      0.75      7166

Confusion Matrix:
[[ 439   77  200  170]
 [ 209   90  283   77]
 [  82   46 1248  132]
 [ 246   35  129 3703]]

Top feature importances:
1. agency_NYPD: 0.364707
2. agency_DSNY: 0.060779
3. complaint_type_Heat/Hot Water: 0.057887
4. agency_HPD: 0.049694
5. agency_DHS: 0.031857
6. agency_DEP: 0.028863
7. complaint_type_Vendor Enforcement: 0.019443
8. complaint_type_Traffic Signal Condition: 0.018399
9. complaint_type_Graffiti: 0.017278
10. complaint_type_Street Condition: 0.015595
11. complaint_type_For Hire Vehicle Complaint: 0.011072
12. complaint_type_Noise: 0.010947
13. complaint_type_Indoor Air Quality: 0.010438
14. agency_TLC: 0.009295
15. complaint_type_Lost Property: 0.007816
16. complaint_type_Food Establishment: 0.007439
17. complaint_type_Sidewalk Condition: 0.006954
18. complaint_type_Animal in a Park: 0.006861
19. complaint_type_Overgrown Tree/Branches: 0.006820
20. agency_DPR: 0.006133

Accuracy comparison:
- Majority Class Baseline: 0.5740
- Logistic Regression: 0.7601
- Original XGBoost: 0.7603
- Enhanced XGBoost: 0.7647
```

## Phase comparison

| Measurement | Phase 1 | Phase 2 |
| --- | --- | --- |
| Cleaned records | 34495 | 35826 |
| Same Day (count / %) | 20874 / 60.51% | 20563 / 57.40% |
| 1-3 Days (count / %) | 4504 / 13.06% | 4428 / 12.36% |
| 3-7 Days (count / %) | 3306 / 9.58% | 3296 / 9.20% |
| Over 7 Days (count / %) | 5811 / 16.85% | 7539 / 21.04% |
| Distinct cleaned complaint types | 161 | 158 |
| Majority Class Baseline accuracy | 0.6052 | 0.5740 |
| Enhanced XGBoost accuracy | 0.7743 | 0.7647 |
| Same Day recall | 0.91 | 0.90 |
| 1-3 Days recall | 0.50 | 0.50 |
| 3-7 Days recall | 0.15 | 0.14 |
| Over 7 Days recall | 0.84 | 0.83 |

## Monthly comparison

| Created month | Phase 1 average hours | Phase 2 average closed hours | Phase 2 closed within 7 days |
| --- | --- | --- | --- |
| 2025-12 | 191.17 | 187.51 | 83.8% |
| 2026-01 | 206.23 | 206.23 | 82.3% |
| 2026-02 | 204.57 | 204.57 | 80.2% |
| 2026-03 | 178.57 | 178.57 | 79.9% |
| 2026-04 | 161.22 | 161.22 | 78.8% |
| 2026-05 | 154.69 | 154.69 | 80.5% |
| 2026-06 | 143.80 | 143.80 | 80.8% |
| 2026-07 | 183.83 | 183.83 | 76.1% |
| 2026-08 | 147.82 | 147.82 | 75.6% |
| 2026-09 | 130.49 | 130.49 | 76.3% |
| 2026-10 | 98.82 | 98.82 | 78.4% |
| 2026-11 | 71.04 | 71.04 | 78.2% |
| 2026-12 | 31.73 | 36.78 | 78.9% |
