from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        description="User request sent to the Agentic AI OS"
    )


class AgentResponse(BaseModel):
    message: str
    intent: str
    selected_agent: str
    result: str
    status: str