import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy import func as sa_func
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.alert import AlertHistory, AlertRule, MetricType
from app.models.metric import MetricSnapshot
from app.models.report import Report
from app.models.server import Server
from app.models.user import User, UserRole
from app.services.email import send_email

REPORTS_DIR = Path(settings.REPORTS_DIR)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


async def _server_averages(
    db: AsyncSession, period_start: datetime, period_end: datetime
) -> list[dict]:
    result = await db.execute(
        select(
            Server.id,
            Server.name,
            sa_func.avg(MetricSnapshot.cpu_percent),
            sa_func.avg(MetricSnapshot.ram_percent),
            sa_func.avg(MetricSnapshot.disk_percent),
        )
        .outerjoin(
            MetricSnapshot,
            (MetricSnapshot.server_id == Server.id)
            & MetricSnapshot.ts.between(period_start, period_end),
        )
        .where(Server.is_active.is_(True))
        .group_by(Server.id, Server.name)
        .order_by(Server.name)
    )
    return [
        {
            "server_id": server_id,
            "name": name,
            "cpu": round(cpu, 1) if cpu is not None else None,
            "ram": round(ram, 1) if ram is not None else None,
            "disk": round(disk, 1) if disk is not None else None,
        }
        for server_id, name, cpu, ram, disk in result.all()
    ]


async def _offline_counts(
    db: AsyncSession, period_start: datetime, period_end: datetime
) -> dict[uuid.UUID, int]:
    result = await db.execute(
        select(AlertHistory.server_id, sa_func.count(AlertHistory.id))
        .join(AlertRule, AlertRule.id == AlertHistory.rule_id)
        .where(
            AlertRule.metric_type == MetricType.status,
            AlertHistory.triggered_at.between(period_start, period_end),
        )
        .group_by(AlertHistory.server_id)
    )
    return dict(result.all())


async def _total_alerts(db: AsyncSession, period_start: datetime, period_end: datetime) -> int:
    result = await db.execute(
        select(sa_func.count(AlertHistory.id)).where(
            AlertHistory.triggered_at.between(period_start, period_end)
        )
    )
    return result.scalar_one()


def _styled_table(data: list[list]) -> Table:
    table = Table(data, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111113")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f7")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def _build_pdf(
    path: Path,
    period_start: datetime,
    period_end: datetime,
    server_rows: list[dict],
    offline_counts: dict[uuid.UUID, int],
    total_alerts: int,
) -> None:
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleVR", parent=styles["Title"], fontSize=20, spaceAfter=4)
    subtitle_style = ParagraphStyle(
        "SubtitleVR", parent=styles["Normal"], textColor=colors.HexColor("#6b6b70")
    )

    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    elements = [
        Paragraph("VR Monitor — Relatório Semanal", title_style),
        Paragraph(f"Período: {period_start:%d/%m/%Y} a {period_end:%d/%m/%Y}", subtitle_style),
        Spacer(1, 16),
    ]

    ranked = sorted(
        (r for r in server_rows if r["cpu"] is not None), key=lambda r: r["cpu"], reverse=True
    )[:5]
    if ranked:
        elements.append(Paragraph("Ranking de CPU (top 5)", styles["Heading2"]))
        elements.append(
            _styled_table([["Servidor", "CPU médio (%)"]] + [[r["name"], r["cpu"]] for r in ranked])
        )
        elements.append(Spacer(1, 16))

    elements.append(Paragraph("Métricas por servidor", styles["Heading2"]))
    metrics_data = [["Servidor", "CPU (%)", "RAM (%)", "Disco (%)", "Quedas no período"]]
    for r in server_rows:
        metrics_data.append(
            [
                r["name"],
                r["cpu"] if r["cpu"] is not None else "—",
                r["ram"] if r["ram"] is not None else "—",
                r["disk"] if r["disk"] is not None else "—",
                offline_counts.get(r["server_id"], 0),
            ]
        )
    elements.append(_styled_table(metrics_data))
    elements.append(Spacer(1, 16))
    elements.append(
        Paragraph(f"Total de alertas disparados no período: {total_alerts}", styles["Normal"])
    )

    doc.build(elements)


async def generate_weekly_report(db: AsyncSession, send: bool = True) -> Report:
    period_end = datetime.now(timezone.utc)
    period_start = period_end - timedelta(days=7)

    server_rows = await _server_averages(db, period_start, period_end)
    offline_counts = await _offline_counts(db, period_start, period_end)
    total_alerts = await _total_alerts(db, period_start, period_end)

    report_id = uuid.uuid4()
    filename = f"vr-monitor-report-{period_end:%Y%m%d}-{report_id.hex[:8]}.pdf"
    path = REPORTS_DIR / filename
    _build_pdf(path, period_start, period_end, server_rows, offline_counts, total_alerts)

    sent_to: list[str] = []
    if send:
        result = await db.execute(
            select(User.email).where(User.role == UserRole.admin, User.is_active.is_(True))
        )
        sent_to = [row[0] for row in result.all()]
        if sent_to:
            await send_email(
                sent_to,
                subject="[VR Monitor] Relatório semanal disponível",
                body=(
                    f"O relatório semanal ({period_start:%d/%m} a {period_end:%d/%m}) "
                    "foi gerado e está anexado."
                ),
                attachment_path=str(path),
                attachment_name=filename,
            )

    report = Report(
        id=report_id,
        period_start=period_start,
        period_end=period_end,
        file_path=str(path),
        sent_to=sent_to,
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report
