import json
import numpy as np
import matplotlib.pyplot as plt
import csv
import os

# -------------------------
# Configuration
# -------------------------
FILES = {
    "0.5 m": "tests/distance_0_5m_qos1.json",
    "1.83 m": "tests/distance_1_83m_qos1.json",
    "2.4 m": "tests/distance_2_4m_qos1.json"
}

# Valid latency range (ms)
MIN_LATENCY = 0
MAX_LATENCY = 5000   # everything above is considered broken measurement

OUTPUT_CSV = "results/summary_distance_qos1.csv"
OUTPUT_PLOT = "results/boxplot_distance_qos1.png"

# -------------------------
# Helper function
# -------------------------
def load_latencies(filename):
    latencies = []
    with open(filename, "r") as f:
        for line in f:
            try:
                data = json.loads(line)
                latency = float(data["latency_ms"])

                # Filter invalid values
                if MIN_LATENCY <= latency <= MAX_LATENCY:
                    latencies.append(latency)

            except Exception:
                pass
    return latencies


# -------------------------
# Load all datasets
# -------------------------
datasets = {}
for distance, file in FILES.items():
    datasets[distance] = load_latencies(file)


# -------------------------
# Print summary to terminal
# -------------------------
print("\n=== DISTANCE LATENCY SUMMARY (QoS1, filtered 0–5000 ms) ===\n")

summary_rows = []

for distance, values in datasets.items():
    if len(values) == 0:
        print(f"{distance}: No valid samples!")
        continue

    arr = np.array(values)

    count = len(arr)
    mean = np.mean(arr)
    median = np.median(arr)
    min_v = np.min(arr)
    max_v = np.max(arr)
    std = np.std(arr)
    p95 = np.percentile(arr, 95)

    print(f"Distance = {distance}")
    print(f"Count: {count}")
    print(f"Mean: {mean:.2f} ms")
    print(f"Median: {median:.2f} ms")
    print(f"Min: {min_v:.2f} ms")
    print(f"Max: {max_v:.2f} ms")
    print(f"Std / Jitter: {std:.2f} ms")
    print(f"95th Percentile: {p95:.2f} ms")
    print("-" * 40)

    summary_rows.append([
        distance, count, mean, median, min_v, max_v, std, p95
    ])


# -------------------------
# Save CSV
# -------------------------
os.makedirs("results", exist_ok=True)

with open(OUTPUT_CSV, "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow([
        "Distance (m)",
        "Sample Count",
        "Mean Latency (ms)",
        "Median Latency (ms)",
        "Min Latency (ms)",
        "Max Latency (ms)",
        "Jitter (Standard Deviation) (ms)",
        "95th Percentile (ms)"
    ])
    writer.writerows(summary_rows)

print(f"\nSaved CSV -> {OUTPUT_CSV}")


# -------------------------
# Boxplot
# -------------------------
plt.figure(figsize=(8, 5))
plt.boxplot(
    [datasets[d] for d in FILES.keys()],
    labels=list(FILES.keys()),
    showfliers=True
)
plt.title("Latency vs Distance (QoS1, filtered 0–5000 ms)")
plt.xlabel("Distance between ESP32 nodes")
plt.ylabel("Latency (ms)")
plt.grid(True)

plt.tight_layout()
plt.savefig(OUTPUT_PLOT)
plt.close()

print(f"Saved plot -> {OUTPUT_PLOT}")
