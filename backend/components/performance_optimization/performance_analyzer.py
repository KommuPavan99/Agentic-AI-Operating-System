class PerformanceAnalyzer:

    def __init__(
        self,
        slow_operation_threshold=2.0,
        high_cpu_threshold=80.0,
        high_memory_threshold=85.0
    ):

        self.slow_operation_threshold = slow_operation_threshold
        self.high_cpu_threshold = high_cpu_threshold
        self.high_memory_threshold = high_memory_threshold

    def analyze(self, resource_metrics, execution_metrics):

        total = len(execution_metrics)

        successful = sum(
            1 for metric in execution_metrics
            if metric["status"] == "success"
        )

        failed = total - successful

        durations = [
            metric["duration_seconds"]
            for metric in execution_metrics
        ]

        average_latency = (
            sum(durations) / total if total else 0.0
        )

        maximum_latency = max(durations, default=0.0)

        failure_rate = (
            (failed / total) * 100 if total else 0.0
        )

        slow_operations = list(dict.fromkeys(
            metric["operation"]
            for metric in execution_metrics
            if metric["duration_seconds"] > self.slow_operation_threshold
        ))

        bottlenecks = []

        cpu = resource_metrics["cpu_usage_percent"]
        memory = resource_metrics["memory_usage_percent"]

        if cpu >= self.high_cpu_threshold:
            bottlenecks.append({
                "component": "CPU",
                "severity": "HIGH",
                "description": (
                    f"CPU usage is high at {cpu}%."
                )
            })

        if memory >= self.high_memory_threshold:
            bottlenecks.append({
                "component": "Memory",
                "severity": "HIGH",
                "description": (
                    f"System memory usage is high at {memory}%."
                )
            })

        for operation in slow_operations:
            bottlenecks.append({
                "component": operation,
                "severity": "MEDIUM",
                "description": (
                    f"Operation '{operation}' exceeded "
                    f"the {self.slow_operation_threshold}-second "
                    "execution threshold."
                )
            })

        if failure_rate >= 10:
            bottlenecks.append({
                "component": "Execution Reliability",
                "severity": "HIGH",
                "description": (
                    f"Execution failure rate is {failure_rate:.2f}%."
                )
            })

        return {
            "performance_summary": {
                "total_executions": total,
                "successful_executions": successful,
                "failed_executions": failed,
                "average_latency_ms": round(
                    average_latency * 1000, 2
                ),
                "maximum_latency_ms": round(
                    maximum_latency * 1000, 2
                ),
                "failure_rate_percent": round(failure_rate, 2),
                "slow_operations": slow_operations
            },
            "bottlenecks": bottlenecks
        }