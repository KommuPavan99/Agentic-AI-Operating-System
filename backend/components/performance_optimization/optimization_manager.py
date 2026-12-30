from datetime import datetime, timezone

from backend.components.performance_optimization.resource_monitor import (
    ResourceMonitor
)

from backend.components.performance_optimization.performance_monitor import (
    PerformanceMonitor
)

from backend.components.performance_optimization.performance_analyzer import (
    PerformanceAnalyzer
)

from backend.components.performance_optimization.optimization_engine import (
    OptimizationEngine
)

from backend.components.performance_optimization.schemas import (
    OptimizationReport
)


class OptimizationManager:

    def __init__(self):

        self.resource_monitor = ResourceMonitor()

        self.performance_monitor = PerformanceMonitor()

        self.performance_analyzer = PerformanceAnalyzer()

        self.optimization_engine = OptimizationEngine()

    def record_execution(
        self,
        operation,
        duration_seconds,
        status="success"
    ):

        return self.performance_monitor.track_execution(
            operation=operation,
            duration_seconds=duration_seconds,
            status=status
        )

    def collect_performance_report(self):

        resource_metrics = (
            self.resource_monitor.get_resource_metrics()
        )

        execution_metrics = (
            self.performance_monitor.get_metrics()
        )

        analysis = self.performance_analyzer.analyze(
            resource_metrics=resource_metrics,
            execution_metrics=execution_metrics
        )

        recommendations = (
            self.optimization_engine.generate_recommendations(
                analysis
            )
        )

        report = {
            "generated_at": datetime.now(timezone.utc),
            "resource_metrics": resource_metrics,
            "performance_summary": analysis["performance_summary"],
            "bottlenecks": analysis["bottlenecks"],
            "recommendations": recommendations
        }

        return OptimizationReport(**report)

    def get_execution_history(self):

        return self.performance_monitor.get_metrics()

    def reset_execution_history(self):

        self.performance_monitor.clear_metrics()