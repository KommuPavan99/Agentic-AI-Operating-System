from pydantic import BaseModel, Field
from typing import List


class WorkflowRequest(BaseModel):
    task_name: str
    steps: List[str] = Field(..., min_length=1)
    max_retries: int = 2


class WorkflowResponse(BaseModel):
    workflow_id: str
    task_name: str
    status: str
    total_steps: int
    completed_steps: int
    results: list