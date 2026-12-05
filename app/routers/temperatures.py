from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

import app.schemas as schemas
import app.crud as crud
from app.database import get_db
from app.services.weather import fetch_temperature

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update", response_model=Dict[str, Any])
async def update_temperatures(db: Session = Depends(get_db)):
    cities = crud.get_cities(db, limit=1000000)

    if not cities:
        raise HTTPException(status_code=404, detail="No cities in database")

    updated_temps = []
    errors = []

    for city in cities:
        try:
            temp_value = await fetch_temperature(city.name)
            temp_data = schemas.TemperatureCreate(temperature=temp_value)
            db_temp = crud.create_temperature(db, temp_data, city_id=city.id)
            updated_temps.append(db_temp)
        except HTTPException as e:
            errors.append({"city": city.name, "error": e.detail})
        except Exception as e:
            errors.append({"city": city.name, "error": str(e)})

    response = {
        "updated_count": len(updated_temps),
        "failed_count": len(errors),
        "updated_temperatures": updated_temps,
        "errors": errors
    }

    if len(updated_temps) == 0 and len(errors) > 0:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update any cities. Errors: {errors}"
        )

    return response
