"""Worker process for the live demo - runs the threads and reports progress as JSON lines."""

import json
import sys
import threading
import time

from py_freethread.cpu_bound import fibonacci

CHUNKS = 300  # per thread, roughly 2-3 seconds of work when running alone
CHUNK_N = 25
REPORT_INTERVAL = 0.05


def main():
    num_threads = int(sys.argv[1])
    done = [0] * num_threads
    finished = [0.0] * num_threads

    def work(i: int):
        for _ in range(CHUNKS):
            fibonacci(CHUNK_N)
            done[i] += 1  # each thread writes only its own slot, so no lock is needed
        finished[i] = time.perf_counter()

    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(num_threads)]
    start = time.perf_counter()
    for t in threads:
        t.start()

    while any(t.is_alive() for t in threads):
        report(done, time.perf_counter() - start)
        time.sleep(REPORT_INTERVAL)

    report(done, max(finished) - start)


def report(done: list[int], elapsed: float):
    """Print each thread's completed fraction and the elapsed time."""
    print(json.dumps({"done": [d / CHUNKS for d in done], "elapsed": elapsed}), flush=True)


if __name__ == "__main__":
    main()
