#!/usr/bin/env python3
"""Live progress demo - watch threads share one core or run in parallel."""

import json
import subprocess
import sys

from rich.console import Console
from rich.progress import BarColumn, Progress, TaskProgressColumn, TimeElapsedColumn

NUM_THREADS = 4


def main():
    console = Console()
    console.print("[bold]Python Free-Threading Demo: Live Progress[/bold]")
    console.print(f"GIL enabled: {sys._is_gil_enabled()}")
    console.print("Every thread does the same amount of work.\n")

    single = run_threads(console, 1)
    multi = run_threads(console, NUM_THREADS)

    console.print(f"1 thread: {single:.2f}s, {NUM_THREADS} threads: {multi:.2f}s")
    console.print(f"Speedup: [bold]{NUM_THREADS * single / multi:.2f}x[/bold]")


def run_threads(console: Console, num_threads: int) -> float:
    """Show one progress bar per thread and return the elapsed seconds."""
    console.print(f"[bold]{num_threads} thread{'s' if num_threads > 1 else ''}[/bold]")

    # the work runs in its own process so that drawing doesn't compete for its GIL
    cmd = [sys.executable, "-m", "py_freethread.live_worker", str(num_threads)]
    columns = "{task.description}", BarColumn(), TaskProgressColumn(), TimeElapsedColumn()

    with (
        subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as proc,
        Progress(*columns, console=console) as progress,
    ):
        bars = [progress.add_task(f"Thread {i}", total=1.0) for i in range(num_threads)]
        elapsed = 0.0

        for line in proc.stdout or ():
            update = json.loads(line)
            elapsed = update["elapsed"]
            for bar, done in zip(bars, update["done"]):
                progress.update(bar, completed=done)

    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)

    console.print()
    return elapsed


if __name__ == "__main__":
    main()
