from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from .agent import root_agent

APP_NAME = "salesforce_agency_assistant"
session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)

app = FastAPI(
    title="Salesforce Agentic Assistant",
    description="Gemini ADK agent with guarded Salesforce REST API tools.",
    version="0.1.0",
)


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=80)
    session_id: str = Field(min_length=1, max_length=80)
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    response: str


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        existing = await session_service.get_session(
            app_name=APP_NAME, user_id=request.user_id, session_id=request.session_id
        )
        if existing is None:
            await session_service.create_session(
                app_name=APP_NAME, user_id=request.user_id, session_id=request.session_id
            )

        content = types.Content(
            role="user",
            parts=[types.Part(text=request.message)],
        )
        final_text = ""
        async for event in runner.run_async(
            user_id=request.user_id,
            session_id=request.session_id,
            new_message=content,
        ):
            if event.is_final_response() and event.content and event.content.parts:
                final_text = "".join(
                    part.text for part in event.content.parts if getattr(part, "text", None)
                )
        if not final_text:
            final_text = "I couldn't produce a response. Please try again."
        return ChatResponse(response=final_text)
    except Exception as exc:
        # Log detailed exceptions in a production deployment; don't leak internals to clients.
        raise HTTPException(status_code=500, detail="Agent request failed.") from exc
