import json
import numpy as np
import pandas as pd

LOG = "ntp_q3_ab_raw.log"   # اسم فایل لاگ
OUT_CSV = "results/q3_ntp_offset_summary.csv"

def load(logfile):
    rows = []
    with open(logfile, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(" ", 1)
            if len(parts) != 2:
                continue
            topic, js = parts
            try:
                d = json.loads(js)
            except Exception:
                continue

            node = d.get("node")
            seq = d.get("seq")
            unix_ms = d.get("unix_ms")
            uptime_ms = d.get("uptime_ms")
            rssi = d.get("rssi_dbm")

            if node not in ("A", "B"):
                continue
            if seq is None or unix_ms is None or uptime_ms is None:
                continue

            rows.append({
                "node": node,
                "seq": int(seq),
                "unix_ms": int(unix_ms),
                "uptime_ms": int(uptime_ms),
                "rssi_dbm": float(rssi) if rssi is not None else np.nan,
            })

    df = pd.DataFrame(rows)
    return df

def summarize_offsets(df):
    # Pair A and B by seq (same tick index)
    a = df[df["node"] == "A"][["seq", "unix_ms", "uptime_ms"]].rename(
        columns={"unix_ms": "unix_ms_A", "uptime_ms": "uptime_ms_A"}
    )
    b = df[df["node"] == "B"][["seq", "unix_ms", "uptime_ms"]].rename(
        columns={"unix_ms": "unix_ms_B", "uptime_ms": "uptime_ms_B"}
    )

    m = a.merge(b, on="seq", how="inner").sort_values("seq")

    # clock offset: B - A (ms)
    m["offset_ms"] = m["unix_ms_B"] - m["unix_ms_A"]

    # also check stability vs uptime (optional drift proxy)
    m["duptime_ms"] = m["uptime_ms_B"] - m["uptime_ms_A"]

    offsets = m["offset_ms"].to_numpy()

    summary = {
        "pairs_used": int(len(m)),
        "offset_mean_ms": float(np.mean(offsets)) if len(offsets) else np.nan,
        "offset_median_ms": float(np.median(offsets)) if len(offsets) else np.nan,
        "offset_std_ms": float(np.std(offsets, ddof=1)) if len(offsets) > 1 else np.nan,
        "offset_min_ms": float(np.min(offsets)) if len(offsets) else np.nan,
        "offset_max_ms": float(np.max(offsets)) if len(offsets) else np.nan,
        "offset_p95_ms": float(np.percentile(offsets, 95)) if len(offsets) else np.nan,
    }

    return m, summary

def main():
    df = load(LOG)
    if df.empty:
        print("No data loaded. Check LOG filename and contents.")
        return

    print("Loaded rows:", len(df))
    print("Counts:", df["node"].value_counts().to_dict())

    paired, summary = summarize_offsets(df)

    print("\n=== Q3 NTP CLOCK OFFSET (B - A) ===")
    for k, v in summary.items():
        print(f"{k}: {v}")

    # Save paired data + summary
    paired.to_csv("results/q3_ntp_offset_pairs.csv", index=False)
    pd.DataFrame([summary]).to_csv(OUT_CSV, index=False)
    print("\nSaved -> results/q3_ntp_offset_pairs.csv")
    print(f"Saved -> {OUT_CSV}")

if __name__ == "__main__":
    main()
