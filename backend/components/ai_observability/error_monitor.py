
import logging
from uuid import uuid4
from datetime import datetime, timezone

from .schemas import ErrorResponse


logger = logging.getLogger(__name__)


class ErrorMonitor:

    def __init__(self, store, event_logger=None):
        self.store = store
        self.event_logger = event_logger

    def capture_error(
        self,
        component,
        exception,
        trace_id=None,
        severity="ERROR",
        metadata=None
    ):

        error = {
            "error_id": str(uuid4()),
            "trace_id": trace_id,
            "component": component,
            "error_type": type(exception).__name__,
            "message": str(exception),
            "severity": severity.upper(),
            "metadata": metadata or {},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        # Store error information
        self.store.insert_error(error)

        # Log the error as an observability event
        if self.event_logger:
            try:
                self.event_logger.log_event(
                    event_type="APPLICATION_ERROR",
                    component=component,
                    message=str(exception),
                    severity=severity,
                    trace_id=trace_id,
                    metadata={
                        "error_id": error["error_id"],
                        "error_type": error["error_type"]
                    }
                )

            except Exception:
                logger.exception(
                    "Failed to create observability event for captured error."
                )

        return ErrorResponse(**error)

    def get_errors(self, limit=100):

        errors = self.store.get_errors(limit)

        return [
            ErrorResponse(**error)
            for error in errors
        ]
