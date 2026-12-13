# Innovation Gate

**When does rejecting a position fix make a tracker lose the robot?**

With 8% contamination, a fixed 9.21 gate produced **10.57 m** mean trajectory RMSE. Adding a reset after four rejected fixes brought this down to **0.87 m**. With clean observations the plain filter did better than the reset strategy.

![Position RMSE (m) across outlier probability conditions](results.svg)

[Study design and limitations](REPORT.md) · [Raw trials](trials.csv) · [Paired intervals](summary.csv) · [Portfolio](https://github.com/the4z)

## Reproduce the experiment

Use a fresh Python 3.13 environment. From this directory run

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python study.py
python inspect_trial.py 0.08 --compare Recover Wide
python inspect_trial.py 0.08 --seed 27
```

The study writes fresh CSV files under `results/`. Compare them with the root snapshots. Add `--data results/trials.csv` to the comparison command to analyze the new run. For a quick smoke test use `python study.py --runs 4 --out smoke`.

Open [explore.html](explore.html) **locally after downloading** to switch metrics, compare means and medians, and inspect a selected condition. It embeds the published summary and works offline. The final command writes `trace.csv`. Time, true and estimated XY, available fix, update decision, normalized innovation squared and injection label are exported. The filter never sees the label.

## Read the experiment

- [Core model](tracking.py) implements the scenario and all four methods.
- [Runner](study.py) pairs trials by seed and computes bootstrap intervals.
- [Trace and pair comparison](inspect_trial.py) lets you inspect a single case or change the reference method.
- [Model tests](test_tracking.py) and [study tests](test_study.py) cover numerical behavior and reproducibility.

## Tóm tắt tiếng Việt

Khi xác suất ngoại lai là 8%, bộ lọc có cơ chế khôi phục đạt RMSE trung bình 0,87 m. Khi không có ngoại lai, bộ lọc cơ bản chính xác hơn. Dữ liệu mô phỏng cho thấy chi phí của việc loại nhầm các phép đo tốt lúc robot đổi hướng.

This is an AI-assisted computational study with synthetic data. No hardware measurements or peer review are claimed.
