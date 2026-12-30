
from typing import Optional, List
from pydantic import BaseModel, Field

from backend.components.workflow_engine.workflow_status import (
    WorkflowStatus,
    StepStatus
)


class WorkflowStep(BaseModel):
    step_id: int
    description: str = Field(..., min_length=1)
    status: StepStatus = StepStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    attempts: int = 0


class WorkflowRequest(BaseModel):
    task_name: str = Field(..., min_length=1)
    steps: List[str] = Field(..., min_length=1)
    max_retries: int = Field(default=2, ge=0, le=5)


class WorkflowResponse(BaseModel):
    workflow_id: str
    task_name: str
    status: WorkflowStatus
    total_steps: int
    completed_steps: int
    failed_steps: int
    results: List[WorkflowStep] = []
    final_result: Optional[str] = None
