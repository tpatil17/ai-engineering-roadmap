from typing import Literal

from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=50, max_length=20000)
    max_words: int = Field(default=100, ge=20, le=300)
    style: Literal["paragraph", "bullets"] = "paragraph"


class SummarizeResponse(BaseModel):
    summary: str
    word_count: int
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: int
