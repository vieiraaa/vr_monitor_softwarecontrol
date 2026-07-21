import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.alert import AlertStatus, MetricType, Operator, Severity


class AlertRuleBase(BaseModel):
    server_id: uuid.UUID | None = None
    metric_type: MetricType
    operator: Operator = Operator.gt
    threshold: float | None = None
    severity: Severity = Severity.warning
    notify_emails: list[str] = []

    @field_validator("threshold")
    @classmethod
    def threshold_required_unless_status(cls, value, info):
        if info.data.get("metric_type") != MetricType.status and value is None:
            raise ValueError("threshold is required for cpu/ram/disk rules")
        return value


class AlertRuleCreate(AlertRuleBase):
    pass


class AlertRuleUpdate(BaseModel):
    metric_type: MetricType | None = None
    operator: Operator | None = None
    threshold: float | None = None
    severity: Severity | None = None
    notify_emails: list[str] | None = None
    is_active: bool | None = None


class AlertRuleOut(AlertRuleBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    created_at: datetime


class AlertHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    rule_id: uuid.UUID
    server_id: uuid.UUID
    triggered_at: datetime
    resolved_at: datetime | None
    value_at_trigger: float | None
    status: AlertStatus
