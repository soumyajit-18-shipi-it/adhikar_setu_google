from __future__ import annotations

from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from ..models.entities import Workspace


class ReportService:
    def _styles(self):
        styles = getSampleStyleSheet()
        styles.add(
            ParagraphStyle(
                name="ReportTitle",
                parent=styles["Title"],
                fontName="Helvetica-Bold",
                fontSize=22,
                textColor=colors.HexColor("#103a7a"),
                spaceAfter=12,
            )
        )
        styles.add(
            ParagraphStyle(
                name="SectionTitle",
                parent=styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=13,
                textColor=colors.HexColor("#103a7a"),
                spaceBefore=8,
                spaceAfter=6,
            )
        )
        return styles

    def build_eligibility_report(self, workspace: Workspace) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=16 * mm, leftMargin=16 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
        styles = self._styles()
        story: list[Any] = []

        story.append(Paragraph("Adhikar Setu", styles["ReportTitle"]))
        story.append(Paragraph("Eligibility Report", styles["Heading1"]))
        story.append(Spacer(1, 8))

        profile = workspace.profile or {}
        summary_rows = [
            ["Business Name", profile.get("business_name", "-")],
            ["Sector", profile.get("sector", "-")],
            ["District", profile.get("district", "-")],
            ["GST Registered", str(profile.get("gst_registered", False))],
            ["Exporter", str(profile.get("exporter", False))],
            ["Women Owned", str(profile.get("women_owned", False))],
        ]
        story.append(Table(summary_rows, colWidths=[55 * mm, 120 * mm], style=self._table_style()))
        story.append(Spacer(1, 8))

        match_result = workspace.match_result or {}
        schemes = match_result.get("schemes", []) if isinstance(match_result, dict) else []
        eligible_schemes = [scheme for scheme in schemes if scheme.get("eligibilityStatus") == "eligible"]
        section_rows = [["Scheme", "Status", "Potential Benefit"]]
        for scheme in eligible_schemes[:10]:
            section_rows.append([
                scheme.get("name", "-"),
                scheme.get("eligibilityStatus", "-"),
                f"₹{int(scheme.get('potentialBenefit', 0)):,.0f}",
            ])
        if len(section_rows) == 1:
            section_rows.append(["No eligible schemes stored yet", "-", "-"])

        story.append(Paragraph("Matched Schemes", styles["SectionTitle"]))
        story.append(Table(section_rows, colWidths=[90 * mm, 35 * mm, 50 * mm], style=self._table_style(header=True)))
        story.append(Spacer(1, 8))

        total_benefit = sum(int(scheme.get("potentialBenefit", 0) or 0) for scheme in eligible_schemes)

        story.append(Paragraph("Key Insight", styles["SectionTitle"]))
        story.append(Paragraph(f"You may be missing approximately ₹{total_benefit:,.0f} in government support based on the latest match result.", styles["BodyText"]))

        doc.build(story)
        return buffer.getvalue()

    def build_loss_report(self, workspace: Workspace) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=16 * mm, leftMargin=16 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
        styles = self._styles()
        story: list[Any] = []

        story.append(Paragraph("Adhikar Setu", styles["ReportTitle"]))
        story.append(Paragraph("Benefit Loss Report", styles["Heading1"]))
        story.append(Spacer(1, 8))

        match_result = workspace.match_result or {}
        schemes = match_result.get("schemes", []) if isinstance(match_result, dict) else []
        rows = [["Scheme", "Potential Benefit", "Status"]]
        total = 0
        for scheme in schemes:
            benefit = int(scheme.get("potentialBenefit", 0))
            total += benefit if scheme.get("eligibilityStatus") == "eligible" else 0
            rows.append([scheme.get("name", "-"), f"₹{benefit:,.0f}", scheme.get("eligibilityStatus", "-")])

        story.append(Table(rows[:11], colWidths=[90 * mm, 40 * mm, 40 * mm], style=self._table_style(header=True)))
        story.append(Spacer(1, 8))
        story.append(Paragraph(f"Total eligible opportunity identified: ₹{total:,.0f}", styles["BodyText"]))

        doc.build(story)
        return buffer.getvalue()

    def build_policy_report(self, analytics: dict[str, Any]) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=16 * mm, leftMargin=16 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
        styles = self._styles()
        story: list[Any] = []

        story.append(Paragraph("Adhikar Setu", styles["ReportTitle"]))
        story.append(Paragraph("Policy Analytics Report", styles["Heading1"]))
        story.append(Spacer(1, 8))

        districts = analytics.get("districts", []) if isinstance(analytics, dict) else []
        high_exclusion_zones = analytics.get("high_exclusion_zones", []) if isinstance(analytics, dict) else []
        rows = [["District", "Registered", "Applied", "Approved", "Participation"]]
        for district in districts[:10]:
            rows.append([
                district.get("district", "-"),
                str(district.get("registered", 0)),
                str(district.get("applied", 0)),
                str(district.get("approved", 0)),
                f"{round(float(district.get('participation_rate', 0)) * 100, 1)}%",
            ])

        story.append(Table(rows, colWidths=[42 * mm, 26 * mm, 26 * mm, 26 * mm, 28 * mm], style=self._table_style(header=True)))
        story.append(Spacer(1, 8))
        story.append(Paragraph("Priority Districts", styles["SectionTitle"]))
        for zone in high_exclusion_zones[:5]:
            district_name = zone.get("district", "-")
            exclusion_rate = round(float(zone.get("exclusion_rate", 0)) * 100, 1)
            participation_rate = round(float(zone.get("participation_rate", 0)) * 100, 1)
            story.append(Paragraph(f"{district_name}: exclusion rate {exclusion_rate}% and participation rate {participation_rate}%.", styles["BodyText"]))
            story.append(Spacer(1, 4))

        doc.build(story)
        return buffer.getvalue()

    def _table_style(self, header: bool = False) -> TableStyle:
        style_commands = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#103a7a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("LEADING", (0, 0), (-1, -1), 11),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d7e2f3")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor("#f7fbff")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]
        return TableStyle(style_commands)


report_service = ReportService()
