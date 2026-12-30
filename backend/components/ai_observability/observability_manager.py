
from datetime import datetime, timezone

from .observability_store import ObservabilityStore
from .event_logger import EventLogger
from .trace_manager import TraceManager
from .error_monitor import ErrorMonitor
from .health_monitor import HealthMonitor
from .quality_evaluator import QualityEvaluator

from .schemas import (
    TraceRequest,
    EventRequest,
    QualityEvaluationRequest,
    ObservabilityReport
)


class ObservabilityManager:

    def __init__(self, db_path=None):

        self.store = ObservabilityStore(db_path)

        self.event_logger = EventLogger(
            self.store
        )

        self.trace_manager = TraceManager(
            self.store,
            self.event_logger
        )

        self.error_monitor = ErrorMonitor(
            self.store,
            self.event_logger
        )

        self.health_monitor = HealthMonitor(
            self.store
        )

        self.quality_evaluator = QualityEvaluator(
            self.store,
            self.event_logger
        )

    # =========================================
    # EVENT MANAGEMENT
    # =========================================

    def record_event(self, request: EventRequest):

        return self.event_logger.record_request(request)

    def get_events(self, limit=100, component=None):

        return self.event_logger.get_events(
            limit,
            component
        )

    # =========================================
    # TRACE MANAGEMENT
    # =========================================

    def start_trace(self, request: TraceRequest):

        return self.trace_manager.start_trace(request)

    def finish_trace(
        self,
        trace_id,
        status="SUCCESS",
        output_summary=None,
        metadata=None
    ):

        return self.trace_manager.finish_trace(
            trace_id=trace_id,
            status=status,
            output_summary=output_summary,
            metadata=metadata
        )

    def get_trace(self, trace_id):

        return self.trace_manager.get_trace(trace_id)

    def get_traces(self, limit=100):

        return self.trace_manager.get_traces(limit)

    # =========================================
    # ERROR MANAGEMENT
    # =========================================

    def capture_error(
        self,
        component,
        exception,
        trace_id=None,
        severity="ERROR",
        metadata=None
    ):

        return self.error_monitor.capture_error(
            component=component,
            exception=exception,
            trace_id=trace_id,
            severity=severity,
            metadata=metadata
        )

    def get_errors(self, limit=100):

        return self.error_monitor.get_errors(limit)

    # =========================================
    # HEALTH MONITORING
    # =========================================

    def check_health(self):

        return self.health_monitor.check_health()

    # =========================================
    # AI QUALITY EVALUATION
    # =========================================

    def evaluate_quality(
        self,
        request: QualityEvaluationRequest
    ):

        return self.quality_evaluator.evaluate(request)

    # =========================================
    # OBSERVABILITY REPORT
    # =========================================

    def generate_report(self):

        counts = self.store.get_counts()

        traces = self.store.get_traces(limit=1000)

        successful_traces = sum(
            1 for trace in traces
            if trace["status"] == "SUCCESS"
        )

        failed_traces = sum(
            1 for trace in traces
            if trace["status"] == "FAILED"
        )

        health = self.check_health()

        return ObservabilityReport(
            generated_at=datetime.now(timezone.utc),
            total_events=counts["events"],
            total_traces=counts["traces"],
            successful_traces=successful_traces,
            failed_traces=failed_traces,
            total_errors=counts["errors"],
            health_status=health.overall_status,
            quality_evaluations=self.store.get_quality_count()
        )
