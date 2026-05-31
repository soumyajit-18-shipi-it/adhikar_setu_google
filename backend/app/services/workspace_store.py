from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from ..db.session import SessionLocal
from ..models.entities import Workspace


class WorkspaceStore:
    def __init__(self, session_factory: type[Session] = SessionLocal) -> None:
        self._session_factory = session_factory

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _to_dict(self, workspace: Workspace) -> dict[str, Any]:
        return {
            "workspace_id": workspace.id,
            "profile": workspace.profile,
            "match_result": workspace.match_result,
            "created_at": workspace.created_at.isoformat() if workspace.created_at else self._now(),
            "updated_at": workspace.updated_at.isoformat() if workspace.updated_at else self._now(),
        }

    def create_workspace(self, user_id: str) -> dict[str, Any]:
        with self._session_factory() as session:
            workspace = session.query(Workspace).filter(Workspace.user_id == user_id).one_or_none()
            if workspace is None:
                workspace = Workspace(user_id=user_id)
                session.add(workspace)
                session.commit()
                session.refresh(workspace)
            return self._to_dict(workspace)

    def get_workspace(self, workspace_id: str, user_id: str | None = None) -> dict[str, Any] | None:
        with self._session_factory() as session:
            workspace = session.get(Workspace, workspace_id)
            if workspace is None:
                return None
            if user_id is not None and workspace.user_id != user_id:
                return None
            return self._to_dict(workspace)

    def save_workspace(
        self,
        workspace_id: str,
        user_id: str,
        profile: dict[str, Any] | None = None,
        match_result: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        with self._session_factory() as session:
            workspace = session.get(Workspace, workspace_id)
            if workspace is None:
                workspace = Workspace(id=workspace_id, user_id=user_id)
                session.add(workspace)
            elif workspace.user_id != user_id:
                raise ValueError("Workspace does not belong to the authenticated user")

            if profile is not None:
                workspace.profile = profile
            if match_result is not None:
                workspace.match_result = match_result
            session.commit()
            session.refresh(workspace)
            return self._to_dict(workspace)


workspace_store = WorkspaceStore()
