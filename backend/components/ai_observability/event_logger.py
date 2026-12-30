
from uuid import uuid4
from datetime import datetime, timezone

from .schemas import EventRequest, EventResponse


class EventLogger:

    def __init__(self, store):
        self.store = store

    def log_event(
        self,
        event_type,
        component,
        message,
        severity="INFO",
        trace_id=None,
        metadata=None
    ):

        event = {
            "event_id": str(uuid4()),
            "event_type": event_type,
            "component": component,
            "message": message,
            "severity": severity.upper(),
            "trace_id": trace_id,
            "metadata": metadata or {},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        self.store.insert_event(event)

        return EventResponse(**event)

    def get_events(self, limit=100, component=None):

        events = self.store.get_events(
            limit=limit,
            component=component
        )

        return [
            EventResponse(**event)
            for event in events
        ]

    def record_request(self, request: EventRequest):

        return self.log_event(
            event_type=request.event_type,
            component=request.component,
            message=request.message,
            severity=request.severity,
            trace_id=request.trace_id,
            metadata=request.metadata
        )
