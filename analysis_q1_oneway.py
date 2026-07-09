import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# =========================
# CONFIG
# =========================

FILES = {
    "0.5 m": "latency_q1_oneway_0p5m_qos1_300samples.log",
    "2.0 m": "latency_q1_oneway_2m_qos1_300samples.log",
    "5.32 m": "latency_q1_oneway_5p32m_qos1_300samples.log",
}

# اگر فایل 2m رو با last300 می‌خوای:
# FILES["2.0 m"] = "latency_q1_oneway_2m_qos1_300samples_last300.log"

# فیلتر دیتای خراب: هر one_way_ms بزرگ‌تر از این عدد حذف می‌شه
MAX_ONEWAY_MS = 2000  # برای Wi-Fi کاملاً منطقیه (2 ثانیه)

OUT_DIR = Path("results")
OUT_DIR.mkdir(exist_ok=True)

OUT_CSV = OUT_DIR / "q1_oneway_latency_summary.csv"
OUT_PLOT = OUT_DIR / "q1_oneway_latency_boxplot.png"


# =========================
# HELPERS
# =========================
def load_oneway(logfile: str):
    """
    Reads mosquitto_sub -v output lines like:
      latency/q1/ack {JSON...}
    Returns:
      one_way_ms array, rssi_dbm array (or None)
    """
    one_way = []
    rssi = []

    with open(logfile, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            # split topic and json
            parts = line.split(" ", 1)
            if len(parts) != 2:
                continue
            topic, js = parts[0], parts[1]

            # we only care about ACK lines that contain one_way_ms
            if "ack" not in topic:
                continue

            try:
                d = json.loads(js)
            except Exception:
                continue

            if "one_way_ms" not in d:
                continue

            ow = d.get("one_way_ms", None)
            rs = d.get("rssi_dbm", None)

            if ow is None:
                continue

            # convert to float safely
            try:
                ow = float(ow)
            except Exception:
                continue

            # filter nonsense / negative
            if ow < 0:
                continue
            if MAX_ONEWAY_MS is not None and ow > MAX_ONEWAY_MS:
                # this catches the broken "592,000,000" values automatically
                continue

            one_way.append(ow)

            if rs is not None:
                try:
                    rssi.append(float(rs))
                except Exception:
                    pass

    return np.array(one_way, dtype=float), (np.array(rssi, dtype=float) if len(rssi) else None)


def summarize(arr: np.ndarray):
    if len(arr) == 0:
        return {
            "Samples": 0,
            "Mean (ms)": np.nan,
            "Median (ms)": np.nan,
            "Min (ms)": np.nan,
            "Max (ms)": np.nan,
            "Std / Jitter (ms)": np.nan,
            "95th Percentile (ms)": np.nan,
        }

    return {
        "Samples": int(len(arr)),
        "Mean (ms)": float(np.mean(arr)),
        "Median (ms)": float(np.median(arr)),
        "Min (ms)": float(np.min(arr)),
        "Max (ms)": float(np.max(arr)),
        "Std / Jitter (ms)": float(np.std(arr, ddof=1)) if len(arr) > 1 else np.nan,
        "95th Percentile (ms)": float(np.percentile(arr, 95)),
    }


# =========================
# MAIN
# =========================
def main():
    rows = []
    boxplot_data = []
    labels = []

    for dist, file in FILES.items():
        if not Path(file).exists():
            print(f"[WARN] Missing file: {file} (distance {dist})")
            data = np.array([])
            rssi = None
        else:
            data, rssi = load_oneway(file)

        s = summarize(data)
        s["Distance"] = dist
        s["Mean RSSI (dBm)"] = float(np.mean(rssi)) if rssi is not None and len(rssi) else np.nan

        rows.append(s)

        if len(data) > 0:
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
        "Mean RSSI (dBm)",
    ])

    print("\n=== Q1 ONE-WAY LATENCY SUMMARY (filtered) ===")
    print(df)

    df.to_csv(OUT_CSV, index=False)
    print(f"\nSaved CSV -> {OUT_CSV}")

    if len(boxplot_data) > 0:
        plt.figure()
        plt.boxplot(boxplot_data, labels=labels, showfliers=True)
        plt.ylabel("One-way latency (ms)")
        plt.title("Q1 One-way latency vs distance (QoS1)")
        plt.tight_layout()
        plt.savefig(OUT_PLOT, dpi=200)
        print(f"Saved plot -> {OUT_PLOT}")
    else:
        print("[WARN] No valid data to plot (all filtered or missing files).")


if __name__ == "__main__":
    main()
