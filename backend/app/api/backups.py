from typing import Annotated

from fastapi import APIRouter, Body, Depends
from sqlalchemy.orm import Session

from ..database.session import get_db
from ..services.backup import export_backup, restore_backup, validate_backup

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


@router.get("/backup")
def export(db: DB):
    with db.begin():
        snapshot = export_backup(db)
    validate_backup(snapshot)
    return snapshot


@router.post("/backup/validate")
def validate(data: Annotated[dict, Body()]):
    return {"valid": True, "records": validate_backup(data)}


@router.post("/backup/restore")
def restore(db: DB, data: Annotated[dict, Body()]):
    return {"restored": True, "records": restore_backup(db, data)}
