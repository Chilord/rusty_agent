from fastapi import FastAPI
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
import subprocess
from Orchestrator.answer import answer_query_stream, answer_query
from .security import verify


app = FastAPI()
FAILURE_MESSAGE = "Sorry, it seems a problem was encountered when generating this request.\n Ensure you have the authorization to use thsi service."


class StreamRequest(BaseModel):
    query: str
    key: str
    sse: bool = False


@app.post("/stream")
def stream(req: StreamRequest):
    if not verify(req.key):
        return StreamingResponse(
            iter([FAILURE_MESSAGE]),
            media_type="text/plain"
        )

    if not req.sse:
        return StreamingResponse(
            answer_query_stream(req.query),
            media_type="text/plain",
        )

    def event_stream():
        for chunk in answer_query_stream(req.query):
            yield f"data: {chunk}\n\n"   # IMPORTANT for SSE

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
    )


@app.post("/complete")
def complete(req: StreamRequest):
    if not verify(req.key):
        return JSONResponse({"error": FAILURE_MESSAGE}, status_code=403)

    response = answer_query(req.query)
    return JSONResponse({"response": response})


if __name__ == "__main__":
        import uvicorn
        uvicorn.run("router:app", host="127.0.0.1", port=8000, reload=True)