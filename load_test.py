"""SmartShop AI - performance/load test (brief Task 4: performance testing).

Runs a concurrent workload against the live API and reports latency
statistics. Usage:

    python load_test.py [total_requests] [concurrency]

Default: 120 requests with 8 concurrent threads across 5 scenarios.
"""
import concurrent.futures
import random
import statistics
import sys
import time
import urllib.request
import json

BASE = "http://127.0.0.1:8000/api"

SCENARIOS = [
    ("GET", "/products/", None),
    ("GET", "/ai/search/?q=" + urllib.parse.quote("warm clothes for winter"), None),
    ("GET", "/ai/search/?q=" + urllib.parse.quote("gifts under 50"), None),
    ("GET", "/ai/recommend/?viewed=1,5", None),
    ("GET", "/ai/reviews/8/summarize/", None),
]

import urllib.parse  # noqa: E402


def one_request(i):
    method, path, _ = random.choice(SCENARIOS)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(BASE + path, timeout=15) as res:
            res.read()
            ok = res.status == 200
    except Exception:
        ok = False
    return (time.perf_counter() - t0) * 1000, ok


def main():
    total = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    print(f"SmartShop AI load test: {total} requests, {workers} concurrent workers, 5 scenarios")
    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(one_request, range(total)))
    wall = time.perf_counter() - t0
    lat = sorted(r[0] for r in results)
    ok = sum(1 for _, o in results if o)
    p = lambda q: lat[min(len(lat) - 1, int(len(lat) * q))]
    print("\nResults")
    print(f"  Success rate : {ok}/{total} ({100*ok/total:.1f}%)")
    print(f"  Throughput   : {total/wall:.1f} req/s")
    print(f"  Latency avg  : {statistics.mean(lat):.1f} ms")
    print(f"  Latency p50  : {p(0.50):.1f} ms")
    print(f"  Latency p95  : {p(0.95):.1f} ms")
    print(f"  Latency max  : {lat[-1]:.1f} ms")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
