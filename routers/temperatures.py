
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

import crud
import schemas

from database import get_db
from services.weather import fetch_all_temperatures


router = APIRouter(
    prefix="/temperatures",
    tags=["Temperatures"],
)


@router.post(
    "/update",
    response_model=schemas.TemperatureUpdateResult,
)
async def update_temperatures(
    db: Session = Depends(get_db),
):
    cities = await run_in_threadpool(
        crud.get_city_targets,
        db,
    )

    if not cities:
        return schemas.TemperatureUpdateResult(
            updated=0,
            failed=[],
            records=[],
        )

    temperatures, errors = await fetch_all_temperatures(
        cities,
    )

    if not temperatures and errors:
        raise HTTPException(
            status_code=502,
            detail=[
                error.model_dump()
                for error in errors
            ],
        )

    try:
        records = await run_in_threadpool(
            crud.create_temperatures,
            db,
            temperatures,
        )
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="City data changed during temperature update",
        )

    return schemas.TemperatureUpdateResult(
        updated=len(records),
        failed=errors,
        records=[
            schemas.Temperature.model_validate(record)
            for record in records
        ],
    )


@router.get(
    "",
    response_model=list[schemas.Temperature],
)
@router.get(
    "/",
    response_model=list[schemas.Temperature],
    include_in_schema=False,
)
def read_temperatures(
    city_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
):
    if city_id is not None:
        db_city = crud.get_city(db, city_id)

        if db_city is None:
            raise HTTPException(
                status_code=404,
                detail="City not found",
            )

    return crud.get_temperatures(db, city_id)
