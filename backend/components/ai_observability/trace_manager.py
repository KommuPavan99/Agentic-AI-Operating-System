
from uuid import uuid4
from datetime import datetime, timezone

from .schemas import TraceRequest, TraceResponse


class TraceManager:

    def __init__(self, store, event_logger=None):
        self.store = store
        self.event_logger = event_logger

    def start_trace(self, request: TraceRequest):

        trace_id = str(uuid4())
        started_at = datetime.now(timezone.utc).isoformat()

        trace = {
            "trace_id": trace_id,
            "operation": request.operation,
            "component": request.component,
            "status": "RUNNING",
            "input_summary": request.input_summary,
            "output_summary": None,
            "duration_ms": None,
            "metadata": request.metadata,
            "started_at": started_at,
            "completed_at": None
        }

        self.store.insert_trace(trace)

        if self.event_logger:
            self.event_logger.log_event(
                event_type="TRACE_STARTED",
                component=request.component,
                message=f"Started operation: {request.operation}",
                trace_id=trace_id
            )

        return TraceResponse(**trace)

    def finish_trace(
        self,
        trace_id,
        status="SUCCESS",
        output_summary=None,
        metadata=None
    ):

        trace = self.store.get_trace(trace_id)

        if not trace:
            raise ValueError(f"Trace not found: {trace_id}")

        if trace["status"] != "RUNNING":
            raise ValueError(
                f"Trace {trace_id} is already {trace['status']}"
            )

        started_at = datetime.fromisoformat(
            trace["started_at"]
        )

        completed_at = datetime.now(timezone.utc)

        duration_ms = (
            completed_at - started_at
        ).total_seconds() * 1000

        updated_metadata = trace.get("metadata") or {}

        if metadata:
            updated_metadata.update(metadata)

        status = status.upper()

        if status not in ("SUCCESS", "FAILED"):
            raise ValueError("Status must be SUCCESS or FAILED")

        updated = self.store.update_trace(
            trace_id,
            {
                "status": status,
                "output_summary": output_summary,
                "duration_ms": round(duration_ms, 2),
                "metadata": updated_metadata,
                "completed_at": completed_at.isoformat()
            }
        )

        if self.event_logger:
            self.event_logger.log_event(
                event_type=f"TRACE_{status}",
                component=trace["component"],
                message=f"Operation {trace['operation']} finished with {status}",
                severity="ERROR" if status == "FAILED" else "INFO",
                trace_id=trace_id
            )

        return TraceResponse(**updated)

    def get_trace(self, trace_id):

        trace = self.store.get_trace(trace_id)

        if not trace:
            return None

        return TraceResponse(**trace)

    def get_traces(self, limit=100):

        traces = self.store.get_traces(limit)

        return [
            TraceResponse(**trace)
            for trace in traces
        ]
