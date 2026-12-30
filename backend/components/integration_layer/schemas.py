from pydantic import BaseModel, Field


class ToolExecutionRequest(BaseModel):

    tool_name: str = Field(
        ...,
        min_length=1
    )

    arguments: dict = Field(
        default_factory=dict
    )