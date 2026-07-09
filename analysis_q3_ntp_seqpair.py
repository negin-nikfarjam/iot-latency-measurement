import json
import os
import statistics
from collections import defaultdict

IN_LOG = "ntp_q3_ab_raw.log"
OUT_DIR = "results"
OUT_PAIRS = os.path.join(OUT_DIR, "q3_ntp_offset_seqpairs.csv")
OUT_SUMMARY = os.path.join(OUT_DIR, "q3_ntp_offset_seqpairs_summary.csv")

def parse_lines(path):
    rows = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # expected format: ntp/q3/state {json}
            try:
                payload = line.split(" ", 1)[1]
                d = json.loads(payload)
                rows.append(d)
            except Exception:
                continue
    return rows

def percentile(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    k = (len(xs)-1) * p
    f = int(k)
    c = min(f+1, len(xs)-1)
    if f == c:
        return float(xs[f])
    return xs[f] + (xs[c]-xs[f]) * (k-f)

def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    rows = parse_lines(IN_LOG)
    by_node_seq = defaultdict(dict)

    for d in rows:
        node = d.get("node")
        seq = d.get("seq")
        if node not in ("A", "B") or seq is None:
            continue
        by_node_seq[node][int(seq)] = {
            "unix_ms": int(d.get("unix_ms", 0)),
            "uptime_ms": int(d.get("uptime_ms", 0))
        }

    common = sorted(set(by_node_seq["A"].keys()) & set(by_node_seq["B"].keys()))
    pairs = []
    for seq in common:
        a = by_node_seq["A"][seq]
        b = by_node_seq["B"][seq]
        offset = b["unix_ms"] - a["unix_ms"]  # B - A
        duptime = b["uptime_ms"] - a["uptime_ms"]
        pairs.append((seq, a["unix_ms"], a["uptime_ms"], b["unix_ms"], b["uptime_ms"], offset, duptime))

    offsets = [p[5] for p in pairs]

    # summary stats
    summary = {
        "pairs_used": len(offsets),
        "offset_mean_ms": statistics.mean(offsets) if offsets else None,
        "offset_median_ms": statistics.median(offsets) if offsets else None,
        "offset_std_ms": statistics.pstdev(offsets) if len(offsets) > 1 else 0.0,
        "offset_min_ms": min(offsets) if offsets else None,
        "offset_max_ms": max(offsets) if offsets else None,
        "offset_p95_ms": percentile(offsets, 0.95),
    }

    with open(OUT_PAIRS, "w", encoding="utf-8") as f:
        f.write("seq,unix_ms_A,uptime_ms_A,unix_ms_B,uptime_ms_B,offset_ms,duptime_ms\n")
        for p in pairs:
            f.write(",".join(map(str, p)) + "\n")

    with open(OUT_SUMMARY, "w", encoding="utf-8") as f:
        f.write(",".join(summary.keys()) + "\n")
        f.write(",".join("" if v is None else str(v) for v in summary.values()) + "\n")

    print("Loaded rows:", len(rows))
    print("Common seq pairs:", len(common))
    print("\n=== Q3 NTP CLOCK OFFSET (B - A), SEQ-PAIRED ===")
    for k, v in summary.items():
        print(f"{k}: {v}")
    print("\nSaved ->", OUT_PAIRS)
    print("Saved ->", OUT_SUMMARY)

if __name__ == "__main__":
    main()
