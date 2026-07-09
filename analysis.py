import json
import numpy as np
import matplotlib.pyplot as plt

# ====== Load data from file ======
filename = "latency_log.json"
latencies = []

with open(filename, "r") as f:
    for line in f:
        try:
            obj = json.loads(line.strip())
            latencies.append(obj["latency_ms"])
        except:
            pass

latencies = np.array(latencies)

# ====== Statistical Results ======
mean_latency = np.mean(latencies)
median_latency = np.median(latencies)
min_latency = np.min(latencies)
max_latency = np.max(latencies)
std_latency = np.std(latencies)

print("====== LATENCY ANALYSIS ======")
print(f"Count: {len(latencies)} samples")
print(f"Mean latency: {mean_latency:.2f} ms")
print(f"Median latency: {median_latency:.2f} ms")
print(f"Min latency: {min_latency} ms")
print(f"Max latency: {max_latency} ms")
print(f"Jitter (std deviation): {std_latency:.2f} ms")

# ====== Histogram ======
plt.figure(figsize=(8,5))
plt.hist(latencies, bins=20, alpha=0.7)
plt.title("Latency Distribution (Histogram)")
plt.xlabel("Latency (ms)")
plt.ylabel("Frequency")
plt.grid(True)
plt.tight_layout()
plt.savefig("fig_latency_histogram.png", dpi=300)
plt.show()
plt.show()

# ====== Boxplot ======
plt.figure(figsize=(6,4))
plt.boxplot(latencies, vert=True)
plt.title("Latency Boxplot")
plt.ylabel("Latency (ms)")
plt.grid(True)
plt.tight_layout()
plt.savefig("fig_latency_boxplot.png", dpi=300)
plt.show()
plt.show()

# ====== Time-series plot ======
plt.figure(figsize=(10,4))
plt.plot(latencies, marker='o')
plt.title("Latency Over Time (Time-Series)")
plt.xlabel("Sample Index")
plt.ylabel("Latency (ms)")
plt.grid(True)
plt.tight_layout()
plt.savefig("fig_latency_timeseries.png", dpi=300)
plt.show()
plt.show()