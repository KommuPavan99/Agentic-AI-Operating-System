from datetime import datetime, timezone

import psutil


class ResourceMonitor:

    def __init__(self):
        self.process = psutil.Process()

    def get_resource_metrics(self):

        cpu_usage = psutil.cpu_percent(interval=0.1)

        memory = psutil.virtual_memory()

        process_memory = self.process.memory_info().rss / (1024 * 1024)

        return {
            "cpu_usage_percent": round(cpu_usage, 2),

            "memory_usage_percent": round(memory.percent, 2),

            "memory_used_mb": round(
                memory.used / (1024 * 1024), 2
            ),

            "memory_total_mb": round(
                memory.total / (1024 * 1024), 2
            ),

            "memory_available_mb": round(
                memory.available / (1024 * 1024), 2
            ),

            "process_memory_mb": round(process_memory, 2),

            "timestamp": datetime.now(timezone.utc)
        }