from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from ...api.dependencies import get_current_user
from ...db.session import get_db
from ...models.entities import User, Workspace
from ...services.analytics_service import AnalyticsService
from ...services.report_service import report_service


router = APIRouter(prefix="/reports", tags=["reports"])
analytics_service = AnalyticsService()


@router.get("/workspaces/{workspace_id}/{report_type}")
async def download_workspace_report(
    workspace_id: str,
    report_type: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    workspace = db.get(Workspace, workspace_id)
    if workspace is None or workspace.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Workspace not found")

    if report_type == "eligibility":
        content = report_service.build_eligibility_report(workspace)
        filename = "eligibility-report.pdf"
    elif report_type == "loss":
        content = report_service.build_loss_report(workspace)
        filename = "loss-report.pdf"
    else:
        raise HTTPException(status_code=400, detail="Unsupported report type")

    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/policy")
async def download_policy_report(current_user: User = Depends(get_current_user)) -> Response:
    analytics = analytics_service.build_exclusion_report().model_dump()
    content = report_service.build_policy_report(analytics)
    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="policy-analytics-report.pdf"'},
    )
