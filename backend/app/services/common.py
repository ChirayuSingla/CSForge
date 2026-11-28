from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import inspect, select

from ..models.entities import Activity


def uid():
    return uuid4().hex


def serialize(row):
    return {column.key: getattr(row, column.key) for column in inspect(row).mapper.column_attrs}


def require(db, model, identity):
    row = db.get(model, identity)
    if row is None:
        raise HTTPException(404, "Record not found")
    return row


def record(db, kind, title, topic="", xp=0, reference=""):
    db.add(Activity(id=uid(), kind=kind, title=title, topic=topic, xp=xp, reference=reference))


def all_rows(db, model):
    return db.scalars(select(model)).all()
