from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import IntegrityError

from app.api.deps import CurrentPlayer, Db, PeriodQuery
from app.services.records import KINDS, RecordKind, fill_record, list_records, new_record


def _save(db: Db) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A record for this day and source already exists") from None


def build_router(kind: RecordKind) -> APIRouter:
    """The same list, create, read, update and delete operations for one record kind."""
    router = APIRouter(prefix=f"/api/{kind.name}", tags=[kind.name])

    def find(record_id: int, player: CurrentPlayer, db: Db):
        record = db.get(kind.model, record_id)
        if record is None or record.player_id != player.id:
            raise HTTPException(404, "Record not found")
        return record

    @router.get("", response_model=list[kind.schema_out])
    def list_all(player: CurrentPlayer, db: Db, period: PeriodQuery):
        return list_records(db, kind, player.id, period.start, period.end)

    @router.post("", response_model=kind.schema_out, status_code=201)
    def create(payload: kind.schema_in, player: CurrentPlayer, db: Db):
        record = new_record(kind, player.id, payload)
        db.add(record)
        _save(db)
        return record

    @router.get("/{record_id}", response_model=kind.schema_out)
    def read(record_id: int, player: CurrentPlayer, db: Db):
        return find(record_id, player, db)

    @router.put("/{record_id}", response_model=kind.schema_out)
    def update(record_id: int, payload: kind.schema_in, player: CurrentPlayer, db: Db):
        record = find(record_id, player, db)
        fill_record(record, payload)
        _save(db)
        return record

    @router.delete("/{record_id}", status_code=204)
    def delete(record_id: int, player: CurrentPlayer, db: Db) -> None:
        db.delete(find(record_id, player, db))
        db.commit()

    return router


routers = [build_router(kind) for kind in KINDS.values()]
