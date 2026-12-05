from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

from roadmap.config import Settings
from roadmap.llm import LLMClient, get_llm
from roadmap.models import SummarizeRequest, SummarizeResponse
from roadmap.retry import call_with_retry


def build_prompt(request: SummarizeRequest) -> str:
    form = "as bullet points" if request.style == "bullets" else "as one paragraph"
    return (
        f"Summarize the following text {form}, "
        f"in at most {request.max_words} words.\n\n"
        f"{request.text}"
    )


app = FastAPI()


@app.post("/summarize")
async def summarize(
    req: SummarizeRequest, llm: Annotated[LLMClient, Depends(get_llm)]
) -> SummarizeResponse:
    settings = Settings()
    prompt = build_prompt(req)
    result = await call_with_retry(
        lambda: llm.complete(prompt),
        attempts=3,
        attempt_timeout=settings.llm_timeout_s,
    )

    word_count = len(result.text.split())
    if word_count == 0 or word_count > req.max_words * 1.5:
        raise HTTPException(status_code=502, detail="bad model output")

    return SummarizeResponse(
        summary=result.text,
        word_count=word_count,
        model=settings.llm_model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        latency_ms=result.latency_ms,
    )
