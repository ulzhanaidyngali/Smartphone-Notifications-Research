from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

EXPERIMENTS = [
    {
        "name": "Experiment 1",
        "file": "Exp 1 Data.csv",
        "condition": "Cond",
        "score": "TotalRecall",
    },
    {
        "name": "Experiment 2",
        "file": "Exp 2 Data.csv",
        "condition": "Condition",
        "score": "NumRecall",
    },
]

CONDITION_NAMES = {
    1: "No notifications",
    2: "Dismiss",
    3: "Read",
}
COMPARISONS = [(1, 3), (1, 2), (2, 3)]


def analyze(config):
    path = DATA / config["file"]
    df = pd.read_csv(path)

    required = ["Sub", config["condition"], config["score"]]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: missing columns: {missing}")

    data = df[required].copy()
    data[config["condition"]] = pd.to_numeric(
        data[config["condition"]], errors="coerce"
    )
    data[config["score"]] = pd.to_numeric(
        data[config["score"]], errors="coerce"
    )
    data = data.dropna(subset=required)

    participant_count = data["Sub"].nunique()
    row_count = len(data)
    conditions_per_person = data.groupby("Sub")[config["condition"]].nunique()
    complete_participants = int((conditions_per_person == 3).sum())

    print(f"\n{config['name']}")
    print(f"Rows used: {row_count}")
    print(f"Unique participants: {participant_count}")
    print(f"Participants with all 3 conditions: {complete_participants}")

    # One score per participant and condition; duplicate combinations are not expected.
    duplicates = data.duplicated(["Sub", config["condition"]]).sum()
    if duplicates:
        raise ValueError(
            f"{config['name']}: found {duplicates} duplicate participant-condition rows."
        )

    data["ConditionName"] = data[config["condition"]].map(CONDITION_NAMES)
    data = data.dropna(subset=["ConditionName"])

    descriptive = (
        data.groupby("ConditionName")[config["score"]]
        .agg(Count="count", Mean="mean", SD="std", Median="median")
        .reindex(["No notifications", "Dismiss", "Read"])
    )
    descriptive.insert(0, "Experiment", config["name"])

    wide = data.pivot(
        index="Sub",
        columns=config["condition"],
        values=config["score"],
    ).dropna(subset=[1, 2, 3])

    test_rows = []
    raw_t_p = []
    raw_w_p = []

    for first, second in COMPARISONS:
        x = wide[first]
        y = wide[second]
        diff = x - y
        n = len(diff)

        t_stat, p_t = stats.ttest_rel(x, y)
        mean_diff = diff.mean()
        sd_diff = diff.std(ddof=1)
        se = sd_diff / np.sqrt(n)
        critical = stats.t.ppf(0.975, n - 1)
        ci_low = mean_diff - critical * se
        ci_high = mean_diff + critical * se
        dz = mean_diff / sd_diff

        _, p_w = stats.wilcoxon(x, y, zero_method="wilcox")

        raw_t_p.append(p_t)
        raw_w_p.append(p_w)

        test_rows.append({
            "Experiment": config["name"],
            "Comparison": f"{CONDITION_NAMES[first]} - {CONDITION_NAMES[second]}",
            "N paired": n,
            "Mean difference": mean_diff,
            "CI lower": ci_low,
            "CI upper": ci_high,
            "t": t_stat,
            "df": n - 1,
            "p raw": p_t,
            "Cohen dz": dz,
            "Wilcoxon p raw": p_w,
        })

    holm_t = multipletests(raw_t_p, method="holm")[1]
    holm_w = multipletests(raw_w_p, method="holm")[1]

    for row, p_t_holm, p_w_holm in zip(test_rows, holm_t, holm_w):
        row["p Holm"] = p_t_holm
        row["Wilcoxon p Holm"] = p_w_holm

    tests = pd.DataFrame(test_rows)

    print("\nDescriptive statistics:")
    print(descriptive.round(4).to_string(index=False))
    print("\nPaired comparisons:")
    print(tests.round(4).to_string(index=False))

    return descriptive, tests


def main():
    all_descriptive = []
    all_tests = []

    for config in EXPERIMENTS:
        descriptive, tests = analyze(config)
        all_descriptive.append(descriptive)
        all_tests.append(tests)

    desc = pd.concat(all_descriptive, ignore_index=True)
    tests = pd.concat(all_tests, ignore_index=True)

    desc.to_csv(RESULTS / "table1_descriptive.csv", index=False)
    tests.to_csv(RESULTS / "table2_paired_comparisons.csv", index=False)

    # Plot means with 95% confidence intervals for each condition.
    conditions = ["No notifications", "Dismiss", "Read"]
    x = np.arange(len(conditions))
    width = 0.36

    fig, ax = plt.subplots(figsize=(9, 5))

    for offset, config in zip([-width / 2, width / 2], EXPERIMENTS):
        df = pd.read_csv(DATA / config["file"])
        condition_col = config["condition"]
        score_col = config["score"]

        summary = (
            df.groupby(condition_col)[score_col]
            .agg(["mean", "std", "count"])
            .reindex([1, 2, 3])
        )
        ci = stats.t.ppf(0.975, summary["count"] - 1) * (
            summary["std"] / np.sqrt(summary["count"])
        )

        ax.bar(
            x + offset,
            summary["mean"].to_numpy(),
            width,
            yerr=ci.to_numpy(),
            capsize=4,
            label=config["name"],
        )

    ax.set_ylabel("Words recalled per list")
    ax.set_xlabel("Notification condition")
    ax.set_title("Mean Words Recalled by Condition (95% CI)")
    ax.set_xticks(x)
    ax.set_xticklabels(conditions)
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS / "Figure1_mean_recall.png", dpi=300)
    plt.close(fig)

    print(f"\nAnalysis complete. Results saved in: {RESULTS}")


if __name__ == "__main__":
    main()
