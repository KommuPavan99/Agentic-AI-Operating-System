from pydantic import BaseModel, Field
from typing import List, Optional


class PlanningRequest(BaseModel):
    objective: str = Field(
        ...,
        min_length=5,
        description="User's main objective"
    )


class PlannedTask(BaseModel):
    task_id: str
    task_name: str
    description: str
    sequence: int
    dependencies: List[str] = []
    status: str = "PENDING"


class PlanningResponse(BaseModel):
    plan_id: str
    objective: str
    status: str
    total_tasks: int
    tasks: List[PlannedTask]
    reasoning: Optional[str] = None