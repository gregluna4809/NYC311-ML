# Phase 3 results

## Constants

| Constant | Value |
| --- | --- |
| TEST_MONTHS | 2 |
| EMBARGO_DAYS | 7 |
| MIN_GROUP_RECORDS | 100 |
| TOP_COMPLAINT_TYPES | 20 |
| CALIBRATION_BINS | 10 |
| OUTPUT_PATH | models/metrics.json |

## evaluate_model.py

### Split

| Measure | Value |
| --- | --- |
| Latest created date | 2026-12-15 |
| Test months | 2026-10, 2026-11 |
| test_start | 2026-10-01 |
| test_end | 2026-11-30 |
| train_end_exclusive | 2026-09-24 |
| train_records | 27590 |
| embargo_records | 700 |
| test_records | 6093 |
| after_test_records | 1443 |

### Variants

| Variant | Train | Test | Accuracy | Majority accuracy | Complaint type lookup accuracy | Macro F1 | Recall 1-3 Days | Recall 3-7 Days | Recall Over 7 Days | Recall Same Day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Random split (old method) | 28660 | 7166 | 0.7647 | 0.574 | 0.7608 | 0.5787 | 0.4955 | 0.1366 | 0.8276 | 0.9003 |
| Time split (main) | 27590 | 6093 | 0.755 | 0.5608 | 0.7607 | 0.5538 | 0.5414 | 0.0557 | 0.8345 | 0.8929 |
| Time split, no month | 27590 | 6093 | 0.7563 | 0.5608 | 0.7607 | 0.5613 | 0.5361 | 0.076 | 0.8398 | 0.8908 |
| Time split, no instant closures in test | 27590 | 6004 | 0.7598 | 0.5543 | 0.7667 | 0.5584 | 0.5414 | 0.0557 | 0.8345 | 0.9053 |
| Time split, no instant closures in training or test | 27037 | 6004 | 0.7637 | 0.5543 | 0.7668 | 0.5617 | 0.5572 | 0.0541 | 0.8541 | 0.9011 |

### Main model

| Accuracy | Majority accuracy | Complaint type lookup accuracy | Macro F1 | Log loss |
| --- | --- | --- | --- | --- |
| 0.755 | 0.5608 | 0.7607 | 0.5538 | 0.6125 |

### Per category

| Category | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| 1-3 Days | 0.4378 | 0.5414 | 0.4841 | 761 |
| 3-7 Days | 0.292 | 0.0557 | 0.0936 | 592 |
| Over 7 Days | 0.6627 | 0.8345 | 0.7387 | 1323 |
| Same Day | 0.9045 | 0.8929 | 0.8987 | 3417 |

### Confusion matrix

| Actual / predicted | 1-3 Days | 3-7 Days | Over 7 Days | Same Day |
| --- | --- | --- | --- | --- |
| 1-3 Days | 412 | 24 | 161 | 164 |
| 3-7 Days | 254 | 33 | 231 | 74 |
| Over 7 Days | 95 | 40 | 1104 | 84 |
| Same Day | 180 | 16 | 170 | 3051 |

### Calibration

| Lower | Upper | Records | Mean probability | Accuracy |
| --- | --- | --- | --- | --- |
| 0.0 | 0.1 | 0 | — | — |
| 0.1 | 0.2 | 0 | — | — |
| 0.2 | 0.3 | 2 | 0.2988 | 0.0 |
| 0.3 | 0.4 | 253 | 0.3636 | 0.332 |
| 0.4 | 0.5 | 738 | 0.4514 | 0.4011 |
| 0.5 | 0.6 | 741 | 0.557 | 0.525 |
| 0.6 | 0.7 | 770 | 0.6466 | 0.5987 |
| 0.7 | 0.8 | 503 | 0.7398 | 0.7316 |
| 0.8 | 0.9 | 211 | 0.8522 | 0.7773 |
| 0.9 | 1.0 | 2875 | 0.9944 | 0.9871 |

Expected calibration error (ECE): 0.0242

### By borough

| Borough | Records | Accuracy | 95% Wilson low | 95% Wilson high | Complaint type lookup accuracy | Most common category | Flag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BROOKLYN | 1944 | 0.7644 | 0.745 | 0.7827 | 0.767 | Same Day |  |
| QUEENS | 1364 | 0.7977 | 0.7755 | 0.8181 | 0.7911 | Same Day |  |
| MANHATTAN | 1348 | 0.7359 | 0.7117 | 0.7587 | 0.7611 | Same Day |  |
| BRONX | 1221 | 0.7207 | 0.6949 | 0.7452 | 0.7256 | Same Day |  |
| STATEN ISLAND | 206 | 0.7136 | 0.6484 | 0.771 | 0.7039 | Same Day |  |
| Unspecified | 10 | 0.7 | 0.3968 | 0.8922 | 0.8 | Over 7 Days | too few to judge |

### By agency

| Agency | Records | Accuracy | 95% Wilson low | 95% Wilson high | Complaint type lookup accuracy | Most common category | Flag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NYPD | 2668 | 0.991 | 0.9866 | 0.9939 | 0.9903 | Same Day |  |
| HPD | 1606 | 0.5803 | 0.556 | 0.6042 | 0.5803 | Over 7 Days |  |
| DSNY | 436 | 0.4908 | 0.4442 | 0.5376 | 0.5183 | 1-3 Days |  |
| DOT | 388 | 0.5851 | 0.5354 | 0.633 | 0.5825 | Over 7 Days |  |
| DEP | 311 | 0.4984 | 0.4432 | 0.5536 | 0.4662 | Same Day |  |
| DOB | 184 | 0.3859 | 0.3185 | 0.4579 | 0.3696 | Same Day |  |
| DPR | 152 | 0.7368 | 0.6616 | 0.8004 | 0.7303 | Over 7 Days |  |
| DHS | 124 | 0.4839 | 0.3977 | 0.571 | 0.8548 | Same Day |  |
| DOHMH | 123 | 0.8211 | 0.744 | 0.8788 | 0.7805 | Over 7 Days |  |
| TLC | 57 | 0.8772 | 0.7675 | 0.9392 | 0.8596 | Over 7 Days | too few to judge |
| DCWP | 32 | 0.6875 | 0.5143 | 0.8205 | 0.6875 | Over 7 Days | too few to judge |
| EDC | 7 | 1.0 | 0.6457 | 1.0 | 1.0 | Over 7 Days | too few to judge |
| OOS | 5 | 1.0 | 0.5655 | 1.0 | 1.0 | Over 7 Days | too few to judge |

### By complaint type

| Complaint type | Records | Accuracy | 95% Wilson low | 95% Wilson high | Complaint type lookup accuracy | Most common category | Flag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Illegal Parking | 976 | 0.9877 | 0.9786 | 0.993 | 0.9877 | Same Day |  |
| Heat/Hot Water | 652 | 0.431 | 0.3935 | 0.4693 | 0.431 | 1-3 Days |  |
| Noise - Residential | 606 | 0.9917 | 0.9808 | 0.9965 | 0.9917 | Same Day |  |
| Blocked Driveway | 328 | 1.0 | 0.9884 | 1.0 | 1.0 | Same Day |  |
| Noise - Street/Sidewalk | 260 | 0.9962 | 0.9785 | 0.9993 | 0.9962 | Same Day |  |
| Unsanitary Condition | 231 | 0.7835 | 0.726 | 0.8318 | 0.7835 | Over 7 Days |  |
| Plumbing | 144 | 0.5417 | 0.4603 | 0.6209 | 0.5417 | Over 7 Days |  |
| Noise - Commercial | 140 | 0.9929 | 0.9607 | 0.9987 | 0.9929 | Same Day |  |
| Street Condition | 127 | 0.3622 | 0.2838 | 0.4487 | 0.3543 | Same Day |  |
| Paint/Plaster | 116 | 0.6121 | 0.5212 | 0.6958 | 0.6121 | Over 7 Days |  |
| Noise | 113 | 0.3274 | 0.2478 | 0.4184 | 0.2566 | Over 7 Days |  |
| Abandoned Vehicle | 106 | 0.9623 | 0.907 | 0.9852 | 0.9623 | Same Day |  |
| Door/Window | 101 | 0.6733 | 0.5769 | 0.7569 | 0.6733 | Over 7 Days |  |
| Water Maintenance | 93 | 0.6344 | 0.533 | 0.7251 | 0.6237 | Same Day | too few to judge |
| Water Leak | 90 | 0.6667 | 0.5642 | 0.7555 | 0.6667 | Over 7 Days | too few to judge |
| Dirty Condition | 80 | 0.3375 | 0.2435 | 0.4464 | 0.4125 | 1-3 Days | too few to judge |
| Noise - Vehicle | 80 | 1.0 | 0.9542 | 1.0 | 1.0 | Same Day | too few to judge |
| Traffic Signal Condition | 76 | 0.8816 | 0.79 | 0.9364 | 0.8816 | Same Day | too few to judge |
| Street Light Condition | 76 | 0.8553 | 0.7591 | 0.9172 | 0.8553 | Over 7 Days | too few to judge |
| General | 76 | 0.7763 | 0.6707 | 0.8554 | 0.7763 | Over 7 Days | too few to judge |

## Accuracy comparison

| Evaluation | Enhanced XGBoost | Majority baseline |
| --- | --- | --- |
| Phase 2 | 0.7647 | 0.5740 |
| Variant 1 (random) | 0.7647 | 0.5740 |
| Variant 2 (time) | 0.7550 | 0.5608 |

## Reproducibility

| Runs | JSON differences excluding generated_at |
| --- | --- |
| 2 | 0 |
