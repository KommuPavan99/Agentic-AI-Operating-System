from collections import deque
from contextlib import contextmanager
from datetime import datetime, timezone
from threading import Lock
from time import perf_counter


class PerformanceMonitor:

    def __init__(self, max_history=1000):

        self.metrics = deque(maxlen=max_history)
        self.lock = Lock()

    def track_execution(
        self,
        operation,
        duration_seconds,
        status="success"
    ):

        if duration_seconds < 0:
            raise ValueError("Execution duration cannot be negative")

        if status not in ("success", "failed"):
            raise ValueError("Status must be success or failed")

        metric = {
            "operation": operation,
            "duration_seconds": round(duration_seconds, 6),
            "status": status,
            "timestamp": datetime.now(timezone.utc)
        }

        with self.lock:
            self.metrics.append(metric)

        return metric

    @contextmanager
    def measure(self, operation):

        start_time = perf_counter()
        status = "success"

        try:
            yield

        except Exception:
            status = "failed"
            raise

        finally:
            duration = perf_counter() - start_time

            self.track_execution(
                operation=operation,
                duration_seconds=duration,
                status=status
            )

    def get_metrics(self):

        with self.lock:
            return list(self.metrics)

    def clear_metrics(self):

        with self.lock:
            self.metrics.clear()