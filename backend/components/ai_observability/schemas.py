
from typing import Any, Optional, Dict, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field


def utc_now():
    return datetime.now(timezone.utc)


class EventRequest(BaseModel):
    event_type: str
    component: str
    message: str
    severity: str = "INFO"
    trace_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class EventResponse(BaseModel):
    event_id: str
    event_type: str
    component: str
    message: str
    severity: str
    trace_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime


class TraceRequest(BaseModel):
    operation: str
    component: str
    input_summary: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TraceResponse(BaseModel):
    trace_id: str
    operation: str
    component: str
    status: str
    input_summary: Optional[str] = None
    output_summary: Optional[str] = None
    duration_ms: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    started_at: datetime
    completed_at: Optional[datetime] = None


class ErrorResponse(BaseModel):
    error_id: str
    trace_id: Optional[str] = None
    component: str
    error_type: str
    message: str
    severity: str
    timestamp: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)


class HealthCheck(BaseModel):
    component: str
    status: str
    message: str
    checked_at: datetime


class HealthResponse(BaseModel):
    overall_status: str
    total_checks: int
    healthy_checks: int
    unhealthy_checks: int
    checks: List[HealthCheck]
    checked_at: datetime


class QualityEvaluationRequest(BaseModel):
    response: str
    execution_status: str = "SUCCESS"
    retrieval_source_count: int = 0
    expected_output: Optional[str] = None


class QualityEvaluationResponse(BaseModel):
    score: float
    rating: str
    execution_success: bool
    response_available: bool
    retrieval_source_count: int
    indicators: Dict[str, Any]
    suggestions: List[str]
    evaluated_at: datetime


class ObservabilityReport(BaseModel):
    generated_at: datetime
    total_events: int
    total_traces: int
    successful_traces: int
    failed_traces: int
    total_errors: int
    health_status: str
    quality_evaluations: int
