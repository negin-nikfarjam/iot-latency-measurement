import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------- CONFIG: فایل‌ها را اینجا ست کن ----------
FILES = {
    "0.5 m": "latency_q1_rtt_0p5m_qos1_300samples.log",
    "2.0 m": "latency_q1_rtt_2m_qos1_300samples.log",
    "5.32 m": "latency_q1_rtt_5p32m_qos1_300samples.log",
}

# فیلتر منطقی برای outlierها (می‌تونی None کنی اگر نخواستی)
MAX_RTT_MS = 5000  # مثلا 5000ms؛ یا None

OUT_DIR = Path("results")
OUT_DIR.mkdir(exist_ok=True)

OUT_CSV  = OUT_DIR / "q1_rtt_latency_summary.csv"
OUT_PLOT = OUT_DIR / "q1_rtt_latency_boxplot.png"


def load_rtt(logfile: str):
    """
    فایل mosquitto_sub -v رو می‌خونه.
    هر خط مثل:
    latency/q1/rtt {JSON...}
    """
    rtt = []
    with open(logfile, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split(" ", 1)
            if len(parts) != 2:
                continue

            topic, js = parts[0], parts[1]
            if "rtt" not in topic:
                continue

            try:
                d = json.loads(js)
            except Exception:
                continue

            if "rtt_ms" not in d:
                continue

            val = d.get("rtt_ms")
            if val is None:
                continue

            try:
                val = float(val)
            except Exception:
                continue

            if val < 0:
                continue
            if MAX_RTT_MS is not None and val > MAX_RTT_MS:
                continue

            rtt.append(val)

    return np.array(rtt)


def summarize(arr: np.ndarray):
    return {
        "Samples": int(len(arr)),
        "Mean (ms)": float(np.mean(arr)) if len(arr) else np.nan,
        "Median (ms)": float(np.median(arr)) if len(arr) else np.nan,
        "Min (ms)": float(np.min(arr)) if len(arr) else np.nan,
        "Max (ms)": float(np.max(arr)) if len(arr) else np.nan,
        "Std / Jitter (ms)": float(np.std(arr, ddof=1)) if len(arr) > 1 else np.nan,
        "95th Percentile (ms)": float(np.percentile(arr, 95)) if len(arr) else np.nan,
    }


def main():
    rows = []
    boxplot_data = []
    labels = []

    for dist, file in FILES.items():
        if not Path(file).exists():
            print(f"[WARN] Missing file: {file} (distance {dist})")
            s = summarize(np.array([]))
            s["Distance"] = dist
            rows.append(s)
            continue

        data = load_rtt(file)
        s = summarize(data)
        s["Distance"] = dist
        rows.append(s)

        if len(data):
            boxplot_data.append(data)
            labels.append(dist)

    df = pd.DataFrame(rows, columns=[
        "Distance",
        "Samples",
        "Mean (ms)",
        "Median (ms)",
        "Min (ms)",
        "Max (ms)",
        "Std / Jitter (ms)",
        "95th Percentile (ms)",
    ])

    print("\n=== Q1 RTT LATENCY SUMMARY (filtered) ===")
    print(df)

    df.to_csv(OUT_CSV, index=False)
    print(f"\nSaved CSV -> {OUT_CSV}")

    if len(boxplot_data):
        plt.figure()
        plt.boxplot(boxplot_data, labels=labels, showfliers=True)
        plt.ylabel("RTT (ms)")
        plt.title("Q1 RTT vs distance (QoS1)")
        plt.tight_layout()
        plt.savefig(OUT_PLOT, dpi=200)
        print(f"Saved plot -> {OUT_PLOT}")
    else:
        print("[WARN] No data to plot.")


if __name__ == "__main__":
    main()
