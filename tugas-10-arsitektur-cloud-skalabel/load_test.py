"""
Tugas 10 - Load Test Sederhana

Mengirim banyak request konkuren ke Load Balancer (http://localhost:8080)
dan menghitung distribusi beban per instance, latensi, serta tingkat kegagalan.
"""

import argparse
import threading
import time
import urllib.request
from collections import Counter

TARGET_URL = "http://localhost:8080/"
TOTAL_REQUESTS = 300
CONCURRENCY = 30

hasil = Counter()
latencies_ms = []
lock = threading.Lock()


def parse_instance_id(body: str) -> str:
    text = body.strip()
    if ":" in text:
        return text.split(":", 1)[1].strip()
    return text or "UNKNOWN"


def kirim_request(url: str, sem: threading.Semaphore):
    try:
        t0 = time.perf_counter()
        with urllib.request.urlopen(url, timeout=10) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        instance_id = parse_instance_id(body)
        with lock:
            hasil[instance_id] += 1
            latencies_ms.append(elapsed_ms)
    except Exception:
        with lock:
            hasil["ERROR"] += 1
    finally:
        sem.release()


def percentile(sorted_values, pct: float) -> float:
    if not sorted_values:
        return 0.0
    idx = int(round((pct / 100.0) * (len(sorted_values) - 1)))
    return sorted_values[max(0, min(idx, len(sorted_values) - 1))]


def main():
    parser = argparse.ArgumentParser(description="Load test untuk simulasi Load Balancer Tugas 10")
    parser.add_argument("--url", default=TARGET_URL, help="Target URL (default: http://localhost:8080/)")
    parser.add_argument("--requests", type=int, default=TOTAL_REQUESTS, help="Total request (default: 300)")
    parser.add_argument("--concurrency", type=int, default=CONCURRENCY, help="Jumlah thread konkuren (default: 30)")
    parser.add_argument("--label", default="", help="Label skenario (mis. horizontal-3, horizontal-4, vertical-1)")
    args = parser.parse_args()

    header = f"=== Load Test {args.label} ===" if args.label else "=== Load Test ==="
    print(header)
    print(f"Target      : {args.url}")
    print(f"Requests    : {args.requests}")
    print(f"Concurrency : {args.concurrency}")
    print("Menjalankan...")

    sem = threading.Semaphore(args.concurrency)
    threads = []
    start = time.perf_counter()

    for _ in range(args.requests):
        sem.acquire()
        t = threading.Thread(target=kirim_request, args=(args.url, sem))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    durasi = time.perf_counter() - start
    total_error = hasil.get("ERROR", 0)
    total_sukses = args.requests - total_error
    throughput = args.requests / durasi if durasi > 0 else 0.0

    lat_sorted = sorted(latencies_ms)
    avg_ms = sum(lat_sorted) / len(lat_sorted) if lat_sorted else 0.0
    min_ms = lat_sorted[0] if lat_sorted else 0.0
    p50_ms = percentile(lat_sorted, 50)
    p95_ms = percentile(lat_sorted, 95)
    max_ms = lat_sorted[-1] if lat_sorted else 0.0

    print(f"\nSelesai dalam {durasi:.2f} detik ({throughput:.2f} req/detik)")
    print(f"Sukses / Error: {total_sukses} / {total_error}")
    print(
        f"Latensi (ms)  : min={min_ms:.1f} | avg={avg_ms:.1f} | "
        f"p50={p50_ms:.1f} | p95={p95_ms:.1f} | max={max_ms:.1f}"
    )
    print("\nDistribusi beban per instance:")
    for instance_id, jumlah in hasil.most_common():
        persen = (jumlah / args.requests) * 100.0
        print(f"  {instance_id}: {jumlah} request ({persen:.1f}%)")


if __name__ == "__main__":
    main()
