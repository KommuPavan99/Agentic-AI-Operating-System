from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class ResourceMetrics(BaseModel):
    cpu_usage_percent: float
    memory_usage_percent: float
    memory_used_mb: float
    memory_total_mb: float
    memory_available_mb: float
    process_memory_mb: float
    timestamp: datetime


class ExecutionMetric(BaseModel):
    operation: str
    duration_seconds: float
    status: str
    timestamp: datetime


class PerformanceSummary(BaseModel):
    total_executions: int = 0
    successful_executions: int = 0
    failed_executions: int = 0
    average_latency_ms: float = 0.0
    maximum_latency_ms: float = 0.0
    failure_rate_percent: float = 0.0
    slow_operations: List[str] = Field(default_factory=list)


class Bottleneck(BaseModel):
    component: str
    severity: str
    description: str


class OptimizationRecommendation(BaseModel):
    priority: str
    title: str
    description: str
    suggested_action: str


class OptimizationReport(BaseModel):
    generated_at: datetime
    resource_metrics: ResourceMetrics
    performance_summary: PerformanceSummary
    bottlenecks: List[Bottleneck] = Field(default_factory=list)
    recommendations: List[OptimizationRecommendation] = Field(
        default_factory=list
    )