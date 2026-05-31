from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ...api.dependencies import get_current_user
from ...services.workspace_store import workspace_store
from ...models.entities import User


router = APIRouter(prefix="/workspaces", tags=["workspaces"])


class WorkspaceCreateResponse(BaseModel):
    workspace_id: str
    created_at: str
    updated_at: str
    profile: dict[str, Any] | None = None
    match_result: dict[str, Any] | None = None


class WorkspaceUpdateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    profile: dict[str, Any] | None = None
    match_result: dict[str, Any] | None = Field(default=None, alias="matchResult")


@router.post("", response_model=WorkspaceCreateResponse)
async def create_workspace(current_user: User = Depends(get_current_user)) -> dict[str, Any]:
    return workspace_store.create_workspace(current_user.id)


@router.get("/{workspace_id}", response_model=WorkspaceCreateResponse)
async def get_workspace(workspace_id: str, current_user: User = Depends(get_current_user)) -> dict[str, Any]:
    workspace = workspace_store.get_workspace(workspace_id, current_user.id)
    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace


@router.put("/{workspace_id}", response_model=WorkspaceCreateResponse)
async def update_workspace(workspace_id: str, payload: WorkspaceUpdateRequest, current_user: User = Depends(get_current_user)) -> dict[str, Any]:
    existing = workspace_store.get_workspace(workspace_id, current_user.id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Workspace not found")

    return workspace_store.save_workspace(
        workspace_id=workspace_id,
        user_id=current_user.id,
        profile=payload.profile,
        match_result=payload.match_result,
    )
