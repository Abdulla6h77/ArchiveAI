from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Resource
from app.obsidian import (
    export_resource,
    get_configured_vault_path,
    validate_vault_path,
)
from app.schemas import (
    ExportResult,
    ResourceCreate,
    ResourceRead,
    ResourceUpdate,
    StatsResponse,
    VaultValidationRequest,
    VaultValidationResponse,
)

router = APIRouter(prefix="/resources", tags=["resources"])


def _get_or_404(db: Session, resource_id: str) -> Resource:
    obj = db.get(Resource, resource_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Resource not found")
    return obj


@router.get("", response_model=List[ResourceRead])
def list_resources(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    resource_type: Optional[str] = Query(None, alias="type"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    q = db.query(Resource)
    if search:
        like = f"%{search}%"
        q = q.filter(
            or_(
                Resource.title.ilike(like),
                Resource.understanding.ilike(like),
                Resource.key_takeaways.ilike(like),
                Resource.questions.ilike(like),
                Resource.practical_applications.ilike(like),
                Resource.source_url.ilike(like),
            )
        )
    if category:
        q = q.filter(Resource.category == category)
    if status:
        q = q.filter(Resource.status == status)
    if resource_type:
        q = q.filter(Resource.resource_type == resource_type)
    q = q.order_by(Resource.updated_at.desc())
    return q.offset(skip).limit(limit).all()


@router.get("/stats", response_model=StatsResponse)
def stats(db: Session = Depends(get_db)):
    all_items = db.query(Resource).all()
    by_status = {}
    by_type = {}
    for r in all_items:
        by_status[r.status] = by_status.get(r.status, 0) + 1
        by_type[r.resource_type] = by_type.get(r.resource_type, 0) + 1
    today = datetime.now(timezone.utc).date()
    today_created = sum(1 for r in all_items if r.created_at and r.created_at.date() == today)
    today_updated = sum(1 for r in all_items if r.updated_at and r.updated_at.date() == today)
    recent = sorted(all_items, key=lambda r: r.updated_at, reverse=True)[:5]
    return StatsResponse(
        total=len(all_items),
        by_status=by_status,
        by_type=by_type,
        today_created=today_created,
        today_updated=today_updated,
        recent=recent,
    )


@router.get("/categories", response_model=List[str])
def list_categories(db: Session = Depends(get_db)):
    rows = db.query(Resource.category).distinct().all()
    return sorted({r[0] for r in rows if r[0]})


@router.get("/{resource_id}", response_model=ResourceRead)
def get_resource(resource_id: str, db: Session = Depends(get_db)):
    return _get_or_404(db, resource_id)


@router.post("", response_model=ResourceRead, status_code=201)
def create_resource(payload: ResourceCreate, db: Session = Depends(get_db)):
    obj = Resource(**payload.model_dump())
    if obj.status == "learned" and obj.completion_date is None:
        obj.completion_date = datetime.now(timezone.utc)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{resource_id}", response_model=ResourceRead)
def update_resource(resource_id: str, payload: ResourceUpdate, db: Session = Depends(get_db)):
    obj = _get_or_404(db, resource_id)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(obj, key, value)
    if "status" in data and data.get("status") == "learned" and obj.completion_date is None:
        obj.completion_date = datetime.now(timezone.utc)
    if "status" in data and data.get("status") != "learned":
        # keep completion date if already set; do not clear automatically
        pass
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{resource_id}", status_code=204)
def delete_resource(resource_id: str, db: Session = Depends(get_db)):
    obj = _get_or_404(db, resource_id)
    db.delete(obj)
    db.commit()
    return None


@router.post("/{resource_id}/export", response_model=ExportResult)
def export_resource_endpoint(
    resource_id: str,
    overwrite: bool = Query(False),
    db: Session = Depends(get_db),
):
    obj = _get_or_404(db, resource_id)
    vault_path = get_configured_vault_path()
    result = export_resource(obj, vault_path, overwrite=overwrite)
    if result.success:
        # store relative path
        from pathlib import Path as _P

        try:
            vault = _P(vault_path).expanduser().resolve()
            target = _P(result.path).resolve()
            rel = target.relative_to(vault).as_posix()
            obj.obsidian_note_path = rel
            db.commit()
            db.refresh(obj)
            result.path = str(target)
        except Exception:
            pass
    return result
