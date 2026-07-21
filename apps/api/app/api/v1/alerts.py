import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.alert import AlertHistory, AlertRule, AlertStatus
from app.models.user import User, UserRole
from app.schemas.alert import AlertHistoryOut, AlertRuleCreate, AlertRuleOut, AlertRuleUpdate

router = APIRouter(prefix="/alerts", tags=["alerts"])

write_access = require_role(UserRole.admin, UserRole.infra)
delete_access = require_role(UserRole.admin)


async def _get_rule_or_404(rule_id: uuid.UUID, db: AsyncSession) -> AlertRule:
    result = await db.execute(select(AlertRule).where(AlertRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert rule not found")
    return rule


@router.get("/rules", response_model=list[AlertRuleOut], dependencies=[Depends(get_current_user)])
async def list_rules(db: AsyncSession = Depends(get_db)) -> list[AlertRule]:
    result = await db.execute(select(AlertRule).order_by(AlertRule.created_at.desc()))
    return list(result.scalars().all())


@router.post(
    "/rules",
    response_model=AlertRuleOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_rule(
    payload: AlertRuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(write_access),
) -> AlertRule:
    rule = AlertRule(**payload.model_dump(), created_by=current_user.id)
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.put("/rules/{rule_id}", response_model=AlertRuleOut, dependencies=[Depends(write_access)])
async def update_rule(
    rule_id: uuid.UUID, payload: AlertRuleUpdate, db: AsyncSession = Depends(get_db)
) -> AlertRule:
    rule = await _get_rule_or_404(rule_id, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(rule, field, value)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.delete(
    "/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(delete_access)]
)
async def delete_rule(rule_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> None:
    rule = await _get_rule_or_404(rule_id, db)
    await db.delete(rule)
    await db.commit()


@router.get(
    "/history", response_model=list[AlertHistoryOut], dependencies=[Depends(get_current_user)]
)
async def list_history(
    status_filter: AlertStatus | None = Query(default=None, alias="status"),
    db: AsyncSession = Depends(get_db),
) -> list[AlertHistory]:
    query = select(AlertHistory).order_by(AlertHistory.triggered_at.desc())
    if status_filter is not None:
        query = query.where(AlertHistory.status == status_filter)
    result = await db.execute(query)
    return list(result.scalars().all())


@router.put(
    "/history/{alert_id}/resolve",
    response_model=AlertHistoryOut,
    dependencies=[Depends(write_access)],
)
async def resolve_alert(alert_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> AlertHistory:
    result = await db.execute(select(AlertHistory).where(AlertHistory.id == alert_id))
    alert = result.scalar_one_or_none()
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert.status = AlertStatus.resolved
    alert.resolved_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(alert)
    return alert
