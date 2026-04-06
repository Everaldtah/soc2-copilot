"""
main.py — SOC 2 Copilot FastAPI application
--------------------------------------------
Tracks SOC 2 Type II controls, evidence collection, task assignments,
and generates audit-readiness reports for startups preparing for their
first audit.

Run with:
    uvicorn main:app --reload --port 8000
"""

from __future__ import annotations

import os
from datetime import date
from typing import Literal, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field, HttpUrl

import database as db
import report_generator

load_dotenv()

COMPANY_NAME: str = os.getenv("COMPANY_NAME", "Your Company")

# ---------------------------------------------------------------------------
# Application setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="SOC 2 Copilot",
    description=(
        "SOC 2 compliance evidence collection and workflow automation tool. "
        "Tracks all required controls, collects evidence, assigns tasks, "
        "and generates audit-ready reports."
    ),
    version="1.0.0",
    contact={
        "name": "SOC 2 Copilot",
        "url": "https://soc2copilot.io",
    },
)


@app.on_event("startup")
def startup_event() -> None:
    """Initialise the database (create tables + seed controls) on first run."""
    db.init_db()


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

StatusEnum = Literal["not_started", "in_progress", "complete", "needs_review"]


class ControlSummary(BaseModel):
    id: str
    name: str
    category: str
    status: StatusEnum
    description: str

    class Config:
        from_attributes = True


class ControlDetail(BaseModel):
    id: str
    name: str
    category: str
    status: StatusEnum
    description: str
    requirement: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class EvidenceCreate(BaseModel):
    control_id: str = Field(..., description="ID of the SOC 2 control this evidence supports")
    evidence_type: str = Field(
        ...,
        description=(
            "Type of evidence, e.g. 'policy_document', 'screenshot', "
            "'configuration_export', 'audit_log', 'test_result', 'procedure'"
        ),
    )
    description: str = Field(..., description="Human-readable description of the evidence item")
    url: Optional[str] = Field(
        default=None,
        description="Link to the evidence artifact (Google Drive, Confluence, GitHub, S3, etc.)",
    )
    collected_by: str = Field(..., description="Name or email of the person collecting this evidence")


class EvidenceResponse(BaseModel):
    id: int
    control_id: str
    evidence_type: str
    description: str
    url: Optional[str]
    collected_by: str
    collected_at: str

    class Config:
        from_attributes = True


class StatusUpdate(BaseModel):
    status: StatusEnum = Field(..., description="New status for the control")


class TaskCreate(BaseModel):
    control_id: str = Field(..., description="ID of the SOC 2 control to assign")
    assigned_to: str = Field(..., description="Name or email of the team member responsible")
    due_date: str = Field(
        ...,
        description="ISO 8601 due date (YYYY-MM-DD) for completing this control's evidence",
        examples=["2024-12-31"],
    )
    notes: Optional[str] = Field(
        default=None,
        description="Optional context or instructions for the assignee",
    )


class TaskResponse(BaseModel):
    id: int
    control_id: str
    control_name: Optional[str] = None
    control_category: Optional[str] = None
    assigned_to: str
    due_date: str
    notes: Optional[str]
    status: str
    created_at: str

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get(
    "/health",
    summary="Health check",
    tags=["System"],
)
def health_check() -> dict:
    """Returns 200 OK when the service is running."""
    return {"status": "ok", "service": "soc2-copilot", "company": COMPANY_NAME}


# ---------------------------------------------------------------------------
# Controls
# ---------------------------------------------------------------------------

@app.get(
    "/controls",
    response_model=list[ControlSummary],
    summary="List all SOC 2 controls",
    tags=["Controls"],
)
def list_controls(
    category: Optional[str] = Query(
        default=None,
        description="Filter by category: Security, Availability, Confidentiality, Processing Integrity, Privacy",
    ),
    status: Optional[StatusEnum] = Query(
        default=None,
        description="Filter by status",
    ),
) -> list[dict]:
    """
    Returns all SOC 2 Trust Service Criteria controls pre-seeded into the system.

    Optionally filter by `category` or `status`.
    """
    controls = db.get_all_controls()
    if category:
        controls = [c for c in controls if c["category"].lower() == category.lower()]
    if status:
        controls = [c for c in controls if c["status"] == status]
    return controls


@app.get(
    "/controls/{control_id}",
    response_model=ControlDetail,
    summary="Get a single control with full details and evidence status",
    tags=["Controls"],
)
def get_control(
    control_id: str = Path(..., description="Control ID, e.g. CC6.1"),
) -> dict:
    """
    Returns full details for a specific SOC 2 control, including its
    requirement text, current status, and timestamps.
    """
    ctrl = db.get_control(control_id)
    if ctrl is None:
        raise HTTPException(status_code=404, detail=f"Control '{control_id}' not found")
    # Attach evidence count for convenience
    evidence = db.get_evidence_for_control(control_id)
    ctrl["evidence_count"] = len(evidence)
    return ctrl


@app.put(
    "/controls/{control_id}/status",
    response_model=ControlDetail,
    summary="Update the status of a control",
    tags=["Controls"],
)
def update_status(
    body: StatusUpdate,
    control_id: str = Path(..., description="Control ID, e.g. CC6.1"),
) -> dict:
    """
    Update the workflow status of a SOC 2 control.

    Valid statuses:
    - `not_started` — no work begun
    - `in_progress` — evidence collection underway
    - `needs_review` — evidence collected, awaiting review
    - `complete` — control is fully evidenced and reviewed
    """
    ctrl = db.get_control(control_id)
    if ctrl is None:
        raise HTTPException(status_code=404, detail=f"Control '{control_id}' not found")
    try:
        updated = db.update_control_status(control_id, body.status)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return updated


# ---------------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------------

@app.post(
    "/evidence",
    response_model=EvidenceResponse,
    status_code=201,
    summary="Upload or link evidence for a control",
    tags=["Evidence"],
)
def submit_evidence(body: EvidenceCreate) -> dict:
    """
    Attach an evidence item to a SOC 2 control.

    Evidence can be any artifact that demonstrates compliance, such as:
    - A link to a policy document in Google Drive / Confluence
    - A screenshot of a configuration screen
    - A CSV export of an access review
    - A CI/CD pipeline run showing required approvals
    - A penetration test report URL
    """
    ctrl = db.get_control(body.control_id)
    if ctrl is None:
        raise HTTPException(
            status_code=404,
            detail=f"Control '{body.control_id}' not found. Cannot attach evidence.",
        )
    ev = db.insert_evidence(
        control_id=body.control_id,
        evidence_type=body.evidence_type,
        description=body.description,
        url=body.url,
        collected_by=body.collected_by,
    )
    return ev


@app.get(
    "/evidence/{control_id}",
    response_model=list[EvidenceResponse],
    summary="List all evidence items for a control",
    tags=["Evidence"],
)
def list_evidence(
    control_id: str = Path(..., description="Control ID, e.g. CC6.1"),
) -> list[dict]:
    """
    Returns all evidence items that have been collected for the specified
    SOC 2 control, ordered most-recent first.
    """
    ctrl = db.get_control(control_id)
    if ctrl is None:
        raise HTTPException(status_code=404, detail=f"Control '{control_id}' not found")
    return db.get_evidence_for_control(control_id)


# ---------------------------------------------------------------------------
# Tasks
# ---------------------------------------------------------------------------

@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=201,
    summary="Assign a control to a team member",
    tags=["Tasks"],
)
def create_task(body: TaskCreate) -> dict:
    """
    Creates a task that assigns a SOC 2 control to a specific team member
    with a due date. Use this to distribute evidence collection work across
    your engineering, security, HR, and DevOps teams.
    """
    ctrl = db.get_control(body.control_id)
    if ctrl is None:
        raise HTTPException(
            status_code=404,
            detail=f"Control '{body.control_id}' not found.",
        )
    # Basic date validation
    try:
        date.fromisoformat(body.due_date)
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid due_date '{body.due_date}'. Use ISO 8601 format YYYY-MM-DD.",
        )
    task = db.insert_task(
        control_id=body.control_id,
        assigned_to=body.assigned_to,
        due_date=body.due_date,
        notes=body.notes or "",
    )
    # Enrich with control info
    task["control_name"] = ctrl["name"]
    task["control_category"] = ctrl["category"]
    return task


@app.get(
    "/tasks",
    response_model=list[TaskResponse],
    summary="List all assigned tasks",
    tags=["Tasks"],
)
def list_tasks(
    assigned_to: Optional[str] = Query(
        default=None,
        description="Filter tasks by assignee name or email",
    ),
    status: Optional[str] = Query(
        default=None,
        description="Filter tasks by status (open, closed)",
    ),
) -> list[dict]:
    """
    Returns all task assignments, joined with control name and category.

    Use `assigned_to` to view the workload for a specific team member.
    """
    tasks = db.get_all_tasks()
    if assigned_to:
        tasks = [t for t in tasks if t["assigned_to"].lower() == assigned_to.lower()]
    if status:
        tasks = [t for t in tasks if t["status"].lower() == status.lower()]
    return tasks


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

@app.get(
    "/report/readiness",
    summary="Overall readiness score with category breakdown",
    tags=["Reports"],
)
def readiness_report() -> dict:
    """
    Returns an overall readiness percentage (controls with status=complete / total)
    plus a breakdown by Trust Service Criteria category.

    A score of 100% means all controls have evidence collected and reviewed.
    This does not constitute a formal SOC 2 opinion.
    """
    stats = db.get_readiness_stats()
    return {
        "company": COMPANY_NAME,
        "overall_readiness_pct": stats["overall_readiness_pct"],
        "summary": {
            "total_controls": stats["total_controls"],
            "complete": stats["complete"],
            "in_progress": stats["in_progress"],
            "needs_review": stats["needs_review"],
            "not_started": stats["not_started"],
        },
        "category_breakdown": stats["category_breakdown"],
        "interpretation": (
            "100% = all controls evidenced and reviewed. "
            "Auditors typically want to see evidence covering the full audit period "
            "(minimum 6 months for Type II). This score reflects evidence collection "
            "completeness only."
        ),
    }


@app.get(
    "/report/export",
    response_class=PlainTextResponse,
    summary="Export full audit-readiness report as Markdown text",
    tags=["Reports"],
)
def export_report() -> str:
    """
    Generates and returns a complete, human-readable Markdown audit-readiness
    report covering:
    - Executive summary and overall score
    - Per-category readiness table
    - Each control's status, description, requirement, and all collected evidence
    - Open task list

    Save the output as a `.md` file to share with your auditor or leadership team.
    """
    controls = db.get_all_controls()
    stats = db.get_readiness_stats()
    tasks = db.get_all_tasks()
    return report_generator.generate_report(controls=controls, stats=stats, tasks=tasks)
