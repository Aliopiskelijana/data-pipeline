from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


@router.get("/runs", response_model=list[schemas.PipelineRunOut])
def get_runs(limit: int = 20, db: Session = Depends(get_db)):
    return (
        db.query(models.PipelineRun)
        .order_by(models.PipelineRun.ran_at.desc())
        .limit(limit)
        .all()
    )
