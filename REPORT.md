# Innovation Gate · Experiment notes

When does rejecting a position fix make a tracker lose the robot?

## Experimental design

Simulate 240 steps of 0.2 s. A planar point starts with velocity (1.2, 0.3) m/s. Gaussian acceleration has standard deviation 0.32 m/s² per axis. Two ten-step maneuvers begin at indices 88 and 155. Position fixes have independent 0.65 m noise per axis, a 10% dropout probability and a forced outage on indices 82 through 95. A contaminated fix adds a zero-mean Gaussian jump of standard deviation 9 m per axis.

All filters use state [x, y, vx, vy], a constant-velocity predictor, assumed acceleration deviation 0.65 m/s² and a Joseph covariance update. For innovation v and covariance S, compare vᵀ S⁻¹ v with the threshold using a linear solve. Plain accepts all fixes. Strict and Wide reject above 5.99 and 9.21. Recover uses 9.21 and reinitializes at the fourth consecutive rejected observation with zero velocity and variance 9 per velocity component. Missing data pause the streak.

Compute each trajectory’s root mean squared Euclidean error over all steps, including outages. Average these roots across seeds. The p95 column is also a within-trajectory statistic. A reset consumes the current observation and can consume an outlier.

## Results

Mean across seeds for **position rmse (m)**. Lower is better for this outcome.

| Outlier probability | Plain | Strict | Wide | Recover |
|---|---:|---:|---:|---:|
| 0 | 0.6335 | 19.3802 | 9.3895 | 0.7462 |
| 0.02 | 1.0300 | 19.2430 | 9.8733 | 0.7873 |
| 0.08 | 1.9801 | 19.4891 | 10.5661 | 0.8650 |
| 0.16 | 2.7137 | 19.0907 | 11.8536 | 1.0538 |

At 0.08, changing only the recovery policy lowered RMSE on 77 trajectories, tied on 17 and raised it on two. Recover minus Wide averaged −9.70 m (95% interval −11.20 to −8.17 m). Inspect seed 27 for the largest absolute difference. A turn during the outage can put valid fixes outside the predicted region. Repeated rejection leaves the model extrapolating its old velocity.

With zero contamination, Recover increased RMSE by 0.113 m against Plain (interval 0.100 to 0.126 m). It lost on 95 seeds and tied on one. Recovery limits the damage from rejection but can throw away useful velocity information.

## Uncertainty and replication

The unit of replication is one simulated case. Each condition uses seeds 0 through 95 and evaluates all four methods on the same realization. This gives 384 seed–condition combinations and 1,536 method evaluations. Seeds recur across conditions. Treat conditions as related, and avoid pooling the rows as independent observations.

The [summary](summary.csv) uses Plain as the reference. Within each condition, subtract reference values before resampling paired differences with replacement. Use 2,000 draws of the original sample size, random seed 2026 and the 2.5th and 97.5th percentiles of the simulated means. These are pointwise exploratory intervals. They do not correct for multiple comparisons or capture uncertainty about the simulator itself.

To check another pair or run on new seeds, use

```bash
python inspect_trial.py 0.08 --compare Recover Wide --metric rmse
python study.py --first 10000 --runs 64 --out replication
python inspect_trial.py 0.08 --compare Recover Wide --metric rmse --data replication/trials.csv
```

## Limits and next experiment

The outage overlaps a turn by design. These trials stress model mismatch. Real receivers may have correlated bias or persistent multipath. Shift the outage away from the maneuver and vary its length before choosing a field threshold.

## Background

[Z. Berman, Outliers Rejection in Kalman Filtering (2014)](https://www.ion.org/publications/abstract.cfm?articleID=11714) discusses rejection lockout and recovery. This implementation uses its own synthetic scenario. The numbers above come from this repository's simulator. They are independent of the reference's examples.
