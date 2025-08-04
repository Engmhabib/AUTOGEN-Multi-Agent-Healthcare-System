from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json
import asyncio
import logging
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
import os
from contextlib import asynccontextmanager
from autogen_agents import HealthcareWorkflow

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Pydantic models
class WorkflowRequest(BaseModel):
    patient_id: str
    workflow_id: Optional[str] = "healthcare_discharge_summary"


class WorkflowResponse(BaseModel):
    session_id: str
    status: str
    message: str
    timestamp: datetime


class WorkflowStatus(BaseModel):
    session_id: str
    status: str
    progress: float
    current_agent: Optional[str]
    messages: List[Dict[str, Any]]
    result: Optional[str]


# In-memory storage for workflow sessions
workflow_sessions: Dict[str, Dict] = {}

# Initialize AutoGen workflow manager
workflow_manager = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global workflow_manager
    workflow_manager = HealthcareWorkflow()
    logger.info("AutoGen WorkflowManager initialized")
    yield
    # Shutdown
    logger.info("Application shutting down")


# Initialize FastAPI app
app = FastAPI(
    title="Healthcare Multi-Agent Workflow API",
    description="FastAPI backend for AutoGen healthcare workflows",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Healthcare Multi-Agent Workflow API is running"}


@app.post("/workflow/execute", response_model=WorkflowResponse)
async def execute_workflow(request: WorkflowRequest, background_tasks: BackgroundTasks):
    """Execute a workflow for a given patient ID"""
    try:
        session_id = str(uuid.uuid4())

        # Initialize session
        workflow_sessions[session_id] = {
            "status": "running",
            "progress": 0.0,
            "current_agent": "clinical_data_extractor",
            "messages": [],
            "result": None,
            "start_time": datetime.now(),
        }

        # Execute workflow in background
        background_tasks.add_task(execute_workflow_task, session_id, request.patient_id)

        return WorkflowResponse(
            session_id=session_id,
            status="started",
            message=f"Workflow execution started for patient {request.patient_id}",
            timestamp=datetime.now(),
        )

    except Exception as e:
        logger.error(f"Failed to start workflow: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def execute_workflow_task(session_id: str, patient_id: str):
    """Background task to execute the workflow"""
    try:
        result = await workflow_manager.execute_workflow(patient_id)

        workflow_sessions[session_id].update(
            {
                "status": result["status"],
                "progress": 1.0,
                "messages": result["messages"],
                "result": result["summary"],
            }
        )

    except Exception as e:
        workflow_sessions[session_id].update({"status": "failed", "error": str(e)})
        logger.error(f"Workflow execution failed: {e}")


@app.get("/workflow/status/{session_id}", response_model=WorkflowStatus)
async def get_workflow_status(session_id: str):
    """Get the status of a workflow execution"""
    if session_id not in workflow_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session_data = workflow_sessions[session_id]

    return WorkflowStatus(
        session_id=session_id,
        status=session_data.get("status", "unknown"),
        progress=session_data.get("progress", 0.0),
        current_agent=session_data.get("current_agent"),
        messages=session_data.get("messages", []),
        result=session_data.get("result"),
    )


@app.get("/workflow/stream/{session_id}")
async def stream_workflow_progress(session_id: str):
    """Stream workflow progress using Server-Sent Events"""

    async def event_stream():
        while True:
            if session_id in workflow_sessions:
                session_data = workflow_sessions[session_id]
                yield f"data: {json.dumps(session_data, default=str)}\n\n"

                if session_data.get("status") in ["completed", "failed"]:
                    break

            await asyncio.sleep(1)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/workflow/sessions")
async def list_workflow_sessions():
    """List all workflow sessions"""
    return list(workflow_sessions.keys())


@app.delete("/workflow/sessions/{session_id}")
async def delete_workflow_session(session_id: str):
    """Delete a workflow session"""
    if session_id in workflow_sessions:
        del workflow_sessions[session_id]
        return {"message": f"Session {session_id} deleted"}
    else:
        raise HTTPException(status_code=404, detail="Session not found")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
