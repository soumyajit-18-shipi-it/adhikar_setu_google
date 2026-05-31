from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base


def utcnow() -> datetime:
    return datetime.utcnow()


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: uuid4().hex)
    google_id: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    profile_image: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    role: Mapped[str] = mapped_column(String(32), default="MSME_USER", nullable=False)
    last_login: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Workspace(Base, TimestampMixin):
    __tablename__ = "workspaces"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: uuid4().hex)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=False)
    profile: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    match_result: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class Scheme(Base):
    __tablename__ = "schemes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    official_source_url: Mapped[str] = mapped_column(String(1024), default="", nullable=False)
    application_url: Mapped[str] = mapped_column(String(1024), default="", nullable=False)
    guidelines_pdf: Mapped[str] = mapped_column(String(1024), default="", nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    eligibility_rules: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    required_documents: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    financial_benefits: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    subsidy_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    benefit_ceiling: Mapped[int | None] = mapped_column(Integer, nullable=True)
    application_timeline: Mapped[str] = mapped_column(String(128), default="Rolling", nullable=False)
    scheme_status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
    last_updated_date: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    verification_date: Mapped[str] = mapped_column(String(32), default="", nullable=False)


class SchemeRule(Base, TimestampMixin):
    __tablename__ = "scheme_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scheme_id: Mapped[str] = mapped_column(String(64), ForeignKey("schemes.id", ondelete="CASCADE"), index=True, nullable=False)
    rule_type: Mapped[str] = mapped_column(String(64), nullable=False)
    field_name: Mapped[str] = mapped_column(String(128), nullable=False)
    operator: Mapped[str] = mapped_column(String(32), nullable=False)
    value: Mapped[str] = mapped_column(String(512), nullable=False)
    weight: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)


class EligibilityResult(Base, TimestampMixin):
    __tablename__ = "eligibility_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), index=True, nullable=False)
    scheme_id: Mapped[str] = mapped_column(String(64), ForeignKey("schemes.id", ondelete="CASCADE"), index=True, nullable=False)
    eligibility_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    match_percentage: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    reasons_for: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    reasons_against: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    missing_requirements: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    required_documents: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    potential_benefit: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    estimated_success_probability: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    application_complexity: Mapped[str] = mapped_column(String(64), default="medium", nullable=False)
    expected_timeline: Mapped[str] = mapped_column(String(128), default="Rolling", nullable=False)
    official_source_url: Mapped[str] = mapped_column(String(1024), default="", nullable=False)
    apply_now_url: Mapped[str] = mapped_column(String(1024), default="", nullable=False)


class BenefitCalculation(Base, TimestampMixin):
    __tablename__ = "benefit_calculations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), index=True, nullable=False)
    total_potential: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    maximum_benefit: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    likely_benefit: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conservative_benefit: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    optimistic_benefit: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    missed_opportunity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    year1_projection: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    year3_projection: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    year5_projection: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    breakdown: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)


class UploadedDocument(Base, TimestampMixin):
    __tablename__ = "uploaded_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), index=True, nullable=False)
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(128), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extracted_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    storage_path: Mapped[str] = mapped_column(String(1024), default="", nullable=False)


class RejectionAnalysis(Base, TimestampMixin):
    __tablename__ = "rejection_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), index=True, nullable=False)
    document_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("uploaded_documents.id", ondelete="SET NULL"), nullable=True)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    reasons: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    required_fixes: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(32), default="moderate", nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    estimated_fix_time_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class DistrictAnalyticsRecord(Base, TimestampMixin):
    __tablename__ = "district_analytics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    district: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    registered_msmes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    applications_submitted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    approved_applications: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    participation_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    approval_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    exclusion_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    women_participation_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    exporter_participation_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)


class PolicyRecommendation(Base, TimestampMixin):
    __tablename__ = "policy_recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    district: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    priority: Mapped[str] = mapped_column(String(32), default="medium", nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    evidence: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class SystemSetting(Base, TimestampMixin):
    __tablename__ = "system_settings"

    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="", nullable=False)


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(128), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(128), nullable=False)
    details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class SchemeVerification(Base, TimestampMixin):
    __tablename__ = "scheme_verifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scheme_id: Mapped[str] = mapped_column(String(64), ForeignKey("schemes.id", ondelete="CASCADE"), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    source_url: Mapped[str] = mapped_column(String(1024), default="", nullable=False)
    verified_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)


class ApplicationHistory(Base, TimestampMixin):
    __tablename__ = "application_history"
    __table_args__ = (UniqueConstraint("workspace_id", "scheme_id", name="uq_workspace_scheme_application"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), index=True, nullable=False)
    scheme_id: Mapped[str] = mapped_column(String(64), ForeignKey("schemes.id", ondelete="CASCADE"), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="saved", nullable=False)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
