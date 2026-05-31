from __future__ import annotations

import os
from typing import Generator

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from .base import Base
from ..core.env import load_environment
from ..core.data_loader import load_schemes
from ..models.entities import Scheme


load_environment()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./adhikarsetu.db")
ENGINE_OPTIONS = {"pool_pre_ping": True}
CONNECT_ARGS: dict[str, object] = {}

if DATABASE_URL.startswith("sqlite"):
    CONNECT_ARGS = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, future=True, connect_args=CONNECT_ARGS, **ENGINE_OPTIONS)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from ..models.entities import (  # local import to avoid circular imports during startup
        AuditLog,
        BenefitCalculation,
        DistrictAnalyticsRecord,
        EligibilityResult,
        ApplicationHistory,
        PolicyRecommendation,
        RejectionAnalysis,
        SchemeRule,
        SchemeVerification,
        SystemSetting,
        UploadedDocument,
        User,
        Workspace,
    )

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        if session.execute(select(Scheme.id)).first() is None:
            for scheme in load_schemes():
                scheme_id = str(scheme.get("id", "")).strip()
                if not scheme_id:
                    continue
                session.add(
                    Scheme(
                        id=scheme_id,
                        name=str(scheme.get("name", scheme_id)),
                        department=str(scheme.get("ministry", "")),
                        official_source_url=str(scheme.get("official_source_url", "")),
                        application_url=str(scheme.get("application_url", "")),
                        guidelines_pdf=str(scheme.get("guidelines_pdf", "")),
                        description=str(scheme.get("description", "")),
                        eligibility_rules=scheme.get("eligibility_rules", []),
                        required_documents=scheme.get("required_documents", []),
                        financial_benefits=scheme.get("financial_benefits", {"amount": scheme.get("potential_benefit", 0)}),
                        subsidy_percentage=scheme.get("subsidy_percentage"),
                        benefit_ceiling=scheme.get("benefit_ceiling", scheme.get("potential_benefit", 0)),
                        application_timeline=str(scheme.get("deadline", "Rolling")),
                        scheme_status="active",
                        last_updated_date=str(scheme.get("last_updated_date", "2026-05-31")),
                        verification_date=str(scheme.get("verification_date", "2026-05-31")),
                    )
                )
            session.commit()
