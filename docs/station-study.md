# How similar are delays at consecutive stops?

**Across 1,437 adjacent stop pairs, the previous stop's average was closer to the next stop's average than a single median from the other trains.** This is a comparison of historical station summaries. The source provides no individual trips for validating the journey predictor.

## Observations

The sample contains 1,479 station rows in 42 train files and 270 unique station codes. I kept the file order, skipped each train's first stop as a target, and gave each remaining stop equal weight.

| Estimate for the next station's historical average | Mean absolute difference |
| --- | ---: |
| Median delay across all rows in the other 41 files | 75.41 min |
| Average delay at the preceding stop in the same file | 13.69 min |

The previous-stop estimate had a smaller mean absolute difference in all 42 files. This suggests that location along a route and differences between services matter. Shared routes, repeated station codes and averaging over the same period can all make adjacent observations unusually similar.

## What the result can support

These records summarize stations over a period of time. The comparison cannot estimate an individual train's arrival time or measure the accuracy of the browser demo. The demo takes the previous **train's** delay as input. Here the comparison uses the preceding **station's** historical mean on the same service. A future forecasting test would need timestamped arrivals and a holdout period later than all training records.

## Repeat the calculation

Run the following in the root of this repository. The data stays in a separate checkout.

```sh
git clone https://github.com/ankitaanand28/DA323_IndianRailwayTrainDelayDatasets.git ../rail-source
git -C ../rail-source checkout --detach eccd6cb773b33f5e990f5dc64793e079d2823b52
python station_study.py ../rail-source/Dataset/Train_Route
```

[Analysis code](../station_study.py) · [Test with a hand-computed example](../tests/test_prediction.py)

## Source and attribution

Ankita Anand (2024), [Indian Railways Train Delay Dataset, version 1.0](https://github.com/ankitaanand28/DA323_IndianRailwayTrainDelayDatasets/tree/eccd6cb773b33f5e990f5dc64793e079d2823b52). The author reports a March 2023 to March 2024 collection period. The source dataset is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This study computes adjacent differences and leave-one-train-out medians. These derived summary results are shared under the same terms. No source CSV files are redistributed.
