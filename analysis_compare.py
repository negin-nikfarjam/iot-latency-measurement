import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

QOS0_FILE = Path("tests/qos0/latency_qos0.json")
QOS1_FILE = Path("tests/qos1/latency_qos1.json")

OUT_DIR = Path("results")
OUT_DIR.mkdir(exist_ok=True)

def load_latencies(path: Path):
    lats = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if "latency_ms" in obj:
                    lats.append(float(obj["latency_ms"]))
            except Exception:
                pass
    arr = np.array(lats, dtype=float)
    return arr

def sanitize(arr: np.ndarray):
    # remove NaNs
    arr = arr[~np.isnan(arr)]
    # drop negative values (can happen due to NTP drift)
    arr = arr[arr >= 0]
    return arr

def stats(arr: np.ndarray):
    return {
        "count": int(arr.size),
        "mean": float(np.mean(arr)),
        "median": float(np.median(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "std": float(np.std(arr)),
        "p95": float(np.percentile(arr, 95)),
    }

def save_hist(a0, a1):
    plt.figure(figsize=(9,5))
    plt.hist(a0, bins=20, alpha=0.6, label="QoS0")
    plt.hist(a1, bins=20, alpha=0.6, label="QoS1")
    plt.title("Latency Distribution (Histogram): QoS0 vs QoS1")
    plt.xlabel("Latency (ms)")
    plt.ylabel("Frequency")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT_DIR / "compare_hist_qos0_qos1.png", dpi=300)
    plt.show()

def save_box(a0, a1):
    plt.figure(figsize=(7,5))
    plt.boxplot([a0, a1], labels=["QoS0", "QoS1"], showfliers=True)
    plt.title("Latency Boxplot: QoS0 vs QoS1")
    plt.ylabel("Latency (ms)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "compare_box_qos0_qos1.png", dpi=300)
    plt.show()

def save_timeseries(a0, a1):
    plt.figure(figsize=(10,4))
    plt.plot(a0, marker='o', linewidth=1, markersize=3, label="QoS0")
    plt.title("Latency Over Time (Time-Series) - QoS0")
    plt.xlabel("Sample Index")
    plt.ylabel("Latency (ms)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "timeseries_qos0.png", dpi=300)
    plt.show()

    plt.figure(figsize=(10,4))
    plt.plot(a1, marker='o', linewidth=1, markersize=3, label="QoS1")
    plt.title("Latency Over Time (Time-Series) - QoS1")
    plt.xlabel("Sample Index")
    plt.ylabel("Latency (ms)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "timeseries_qos1.png", dpi=300)
    plt.show()

def save_table(s0, s1):
    # CSV summary (easy to paste into thesis table)
    csv_path = OUT_DIR / "summary_qos0_vs_qos1.csv"
    headers = ["metric", "QoS0", "QoS1"]
    rows = [
        ("Count", s0["count"], s1["count"]),
        ("Mean (ms)", f"{s0['mean']:.2f}", f"{s1['mean']:.2f}"),
        ("Median (ms)", f"{s0['median']:.2f}", f"{s1['median']:.2f}"),
        ("Min (ms)", f"{s0['min']:.2f}", f"{s1['min']:.2f}"),
        ("Max (ms)", f"{s0['max']:.2f}", f"{s1['max']:.2f}"),
        ("Std / Jitter (ms)", f"{s0['std']:.2f}", f"{s1['std']:.2f}"),
        ("95th Percentile (ms)", f"{s0['p95']:.2f}", f"{s1['p95']:.2f}"),
    ]
    with csv_path.open("w", encoding="utf-8") as f:
        f.write(",".join(headers) + "\n")
        for r in rows:
            f.write(f"{r[0]},{r[1]},{r[2]}\n")

    print("\n=== SUMMARY (QoS0 vs QoS1) ===")
    for r in rows:
        print(f"{r[0]:<22}  QoS0={r[1]}   QoS1={r[2]}")
    print(f"\nSaved: {csv_path}")

def main():
    a0 = sanitize(load_latencies(QOS0_FILE))
    a1 = sanitize(load_latencies(QOS1_FILE))

    if a0.size == 0 or a1.size == 0:
        raise SystemExit("ERROR: One of the files has 0 latency samples after parsing.")

    s0 = stats(a0)
    s1 = stats(a1)

    save_table(s0, s1)
    save_hist(a0, a1)
    save_box(a0, a1)
    save_timeseries(a0, a1)

    print(f"\nPlots saved under: {OUT_DIR.resolve()}")

if __name__ == "__main__":
    main()
