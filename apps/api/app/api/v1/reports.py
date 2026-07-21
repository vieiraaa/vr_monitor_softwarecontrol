import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.report import Report
from app.models.user import UserRole
from app.schemas.report import ReportOut
from app.services.reports import generate_weekly_report

router = APIRouter(prefix="/reports", tags=["reports"])

write_access = require_role(UserRole.admin, UserRole.infra)


@router.get("", response_model=list[ReportOut], dependencies=[Depends(get_current_user)])
async def list_reports(db: AsyncSession = Depends(get_db)) -> list[Report]:
    result = await db.execute(select(Report).order_by(Report.generated_at.desc()))
    return list(result.scalars().all())


@router.post(
    "/generate",
    response_model=ReportOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(write_access)],
)
async def generate_report(db: AsyncSession = Depends(get_db)) -> Report:
    return await generate_weekly_report(db)


@router.get("/{report_id}/download", dependencies=[Depends(get_current_user)])
async def download_report(report_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> FileResponse:
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")

    path = Path(report.file_path)
    if not path.exists():
        raise HTTPException(
            status_code=status.HTTP_410_GONE, detail="Report file no longer available"
        )
    return FileResponse(path, media_type="application/pdf", filename=path.name)
