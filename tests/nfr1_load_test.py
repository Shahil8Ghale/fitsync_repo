"""
NFR-1 Performance Benchmark (CS 2450 Final Report)
Requirement NFR-1:
  Calculate conflict detection and display open schedule slots within 1.5 seconds (1500 ms)
  under a load of up to 100 concurrent requests.
Pass Criterion (from Assignment 3 Section 4):
  95% or more of 100 concurrent requests complete in under 1.5 seconds (1500 ms).
"""

import os
import shutil
import statistics
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta

from data_repository import CalendarEvent, DataRepository
from routine_generator import get_default_templates
from schedule_service import ScheduleManager


def run_nfr1_check():
    temp_dir = tempfile.mkdtemp(prefix="fitsync_nfr1_")
    db_path = os.path.join(temp_dir, "nfr1_dense.db")

    try:
        repo = DataRepository(db_path=db_path)
        manager = ScheduleManager(repo)
        template = get_default_templates()["3-Day Full Body Split"]

        # Seed a densely populated 7-day calendar week (5 events/day = 35 commitments)
        base_day = datetime(2026, 12, 28, 0, 0)
        daily_blocks = [
            (8, 0, 9, 15, "Morning Lecture"),
            (10, 0, 11, 30, "Lab Session"),
            (12, 0, 13, 0, "Lunch & Study"),
            (14, 0, 16, 0, "Campus Work Shift"),
            (17, 0, 18, 30, "Project Meeting"),
        ]
        for day_offset in range(7):
            day = base_day + timedelta(days=day_offset)
            for sh, sm, eh, em, title in daily_blocks:
                repo.add_event(
                    CalendarEvent(
                        f"{title} (Day {day_offset + 1})",
                        day.replace(hour=sh, minute=sm),
                        day.replace(hour=eh, minute=em),
                    )
                )

        # Target a conflicting time on Day 1 so every request runs BOTH conflict detection
        # AND nearest open-slot calculation across a densely populated schedule.
        conflicting_request_time = base_day.replace(hour=10, minute=30)
        total_requests = 100

        def single_request(_):
            t0 = time.perf_counter()
            result = manager.scheduleRoutine(template, conflicting_request_time)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            ok = (not result["success"]) and (result["suggested_time"] is not None)
            return ok, elapsed_ms

        latencies_ms = []
        valid_count = 0

        wall_start = time.perf_counter()
        with ThreadPoolExecutor(max_workers=100) as executor:
            futures = [executor.submit(single_request, i) for i in range(total_requests)]
            for future in as_completed(futures):
                ok, ms = future.result()
                if ok:
                    valid_count += 1
                latencies_ms.append(ms)
        wall_total_ms = (time.perf_counter() - wall_start) * 1000.0

        latencies_ms.sort()
        under_threshold = sum(1 for ms in latencies_ms if ms < 1500.0)
        pct_under = (under_threshold / total_requests) * 100.0
        p95_ms = latencies_ms[int(0.95 * total_requests) - 1]
        avg_ms = statistics.mean(latencies_ms)
        max_ms = max(latencies_ms)

        passed = (valid_count == total_requests) and (pct_under >= 95.0)

        print("=" * 64)
        print("FitSync NFR-1 Concurrent Load Benchmark Results")
        print("=" * 64)
        print(f"Concurrent Requests Sent  : {total_requests}")
        print(f"Valid Responses Returned  : {valid_count} / {total_requests}")
        print(f"Average Latency           : {avg_ms:.2f} ms")
        print(f"95th Percentile (p95)     : {p95_ms:.2f} ms")
        print(f"Maximum Latency           : {max_ms:.2f} ms")
        print(f"Total Wall Clock Time     : {wall_total_ms:.2f} ms")
        print(f"Requests Under 1500 ms    : {under_threshold}/{total_requests} ({pct_under:.1f}%)")
        print(f"Required Threshold        : >= 95.0% under 1500 ms (1.5 s)")
        print(f"NFR-1 Verdict             : {'PASS' if passed else 'FAIL'}")
        print("=" * 64)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    run_nfr1_check()
