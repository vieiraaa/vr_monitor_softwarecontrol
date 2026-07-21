from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import AlertHistory, AlertRule, AlertStatus, MetricType, Operator
from app.models.server import Server
from app.services.email import send_email

_COMPARE = {
    Operator.gt: lambda value, threshold: value > threshold,
    Operator.lt: lambda value, threshold: value < threshold,
    Operator.eq: lambda value, threshold: value == threshold,
}


async def _find_open_alert(
    db: AsyncSession, rule_id, server_id
) -> AlertHistory | None:
    result = await db.execute(
        select(AlertHistory).where(
            AlertHistory.rule_id == rule_id,
            AlertHistory.server_id == server_id,
            AlertHistory.status == AlertStatus.open,
        )
    )
    return result.scalar_one_or_none()


async def evaluate_rules(db: AsyncSession, server: Server, metrics: dict) -> None:
    """metrics: {"cpu": float|None, "ram": float|None, "disk": float|None, "status": "online"|"offline"}"""
    result = await db.execute(
        select(AlertRule).where(
            AlertRule.is_active.is_(True),
            (AlertRule.server_id == server.id) | (AlertRule.server_id.is_(None)),
        )
    )
    rules = result.scalars().all()

    for rule in rules:
        if rule.metric_type == MetricType.status:
            triggered = metrics.get("status") == "offline"
            current_value = None
        else:
            current_value = metrics.get(rule.metric_type.value)
            if current_value is None or rule.threshold is None:
                continue
            triggered = _COMPARE[rule.operator](current_value, rule.threshold)

        open_alert = await _find_open_alert(db, rule.id, server.id)

        if triggered and open_alert is None:
            db.add(
                AlertHistory(
                    rule_id=rule.id,
                    server_id=server.id,
                    value_at_trigger=current_value,
                    status=AlertStatus.open,
                )
            )
            await db.flush()
            if rule.notify_emails:
                await send_email(
                    rule.notify_emails,
                    subject=(
                        f"[VR Monitor] Alerta ({rule.severity.value}): "
                        f"{server.name} — {rule.metric_type.value}"
                    ),
                    body=_alert_email_body(rule, server, current_value),
                )

        elif not triggered and open_alert is not None:
            open_alert.status = AlertStatus.resolved
            open_alert.resolved_at = datetime.now(timezone.utc)


def _alert_email_body(rule: AlertRule, server: Server, value: float | None) -> str:
    if rule.metric_type == MetricType.status:
        condition = "servidor offline"
    else:
        op_symbol = {Operator.gt: ">", Operator.lt: "<", Operator.eq: "="}[rule.operator]
        condition = f"{rule.metric_type.value} {op_symbol} {rule.threshold}"

    return (
        f"Servidor: {server.name} ({server.hostname})\n"
        f"Condição disparada: {condition}\n"
        f"Valor atual: {value if value is not None else 'N/A'}\n"
        f"Severidade: {rule.severity.value}\n"
    )
