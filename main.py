import logging
import os

from fastapi import FastAPI, HTTPException, Query, Path, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, asc, desc, func
from sqlalchemy.exc import SQLAlchemyError
from models import HealthCheck, MonitoredService
from database import get_db
from typing import Literal
from pydantic import BaseModel, HttpUrl, Field
from health import check_url
from datetime import datetime
from schemas import HealthCheckResponse, SummaryResponse, CheckResponse, MessageResponse, HomeResponse


os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
# logging.info("Application started")
# logging.warning("This is a warning")
# logging.error("This is an error")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/", response_model=HomeResponse)
def home():
    return {"message": "API Health Monitor is running!"}

class URLRequest(BaseModel):
    url: HttpUrl

class MultipleURLRequest(BaseModel):
    urls: list[HttpUrl] = Field(min_length=1, max_length=10)

class UpdateHealthRequest(BaseModel):
    response_time: float = Field(ge=0, allow_inf_nan=False)


@app.post("/check", status_code=201, response_model=CheckResponse)
def check(request: URLRequest, db: Session = Depends(get_db)):

    try:
        # Step 1: Perform health check
        result = check_url(str(request.url))

        # Step 2: Find existing monitored service
        service = db.execute(
            select(MonitoredService).where(
                MonitoredService.url == str(request.url)
            )
        ).scalar_one_or_none()

        # Step 3: Create service if it doesn't exist
        if not service:
            service = MonitoredService(
                name=str(request.url),
                url=str(request.url)
            )
            db.add(service)
            db.flush()

        # Step 4: Create health check record
        health_check = HealthCheck(
            service_id=service.id,
            status_code=result["status_code"],
            health=result["health"],
            response_time=result["response_time"],
            checked_at=datetime.now(),
            error=result["error"]
        )

        db.add(health_check)
        db.commit()

        logger.info(
            f"Health check completed: URL={request.url}, Health={result['health']}"
        )

        return result

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while inserting health check record")

        raise HTTPException(
            status_code=500,
            detail="Unable to save health check. Please try again."
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error while performing health check")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )


@app.get("/history", response_model=list[HealthCheckResponse])
def history(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    health: Literal["Healthy", "Unhealthy"] | None = None,
    url: str | None = None,
    sort_by: Literal["id", "response_time", "checked_at"] = "id",
    sort_order: Literal["ASC", "DESC"] = "ASC",
    db: Session = Depends(get_db)
):
    try:
        query = select(HealthCheck).options(
            selectinload(HealthCheck.service)
        )

        # Filtering
        if health:
            query = query.where(HealthCheck.health == health)

        if url:
            query = query.where(
                HealthCheck.service.has(
                    MonitoredService.url.ilike(f"%{url}%")
                )
            )

        # Sorting
        sort_columns = {
            "id": HealthCheck.id,
            "response_time": HealthCheck.response_time,
            "checked_at": HealthCheck.checked_at
        }

        sort_column = sort_columns[sort_by]

        if sort_order == "ASC":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))

        # Pagination
        offset = (page - 1) * limit
        query = query.limit(limit).offset(offset)

        # Execute query
        result = db.execute(query)
        records = result.scalars().all()

        return [
            {
                "id": record.id,
                "url": record.service.url if record.service else None,
                "service_name": record.service.name if record.service else None,
                "status_code": record.status_code,
                "health": record.health,
                "response_time": record.response_time,
                "checked_at": record.checked_at,
                "error": record.error
            }
            for record in records
        ]

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while fetching health check history")

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch health check history. Please try again."
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error while fetching health check history")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )


@app.get("/summary", response_model=SummaryResponse)
def summary(db: Session = Depends(get_db)):
    try:
        query = select(
            func.count(HealthCheck.id).label("total_checks"),

            func.count(HealthCheck.id).filter(
                HealthCheck.health == "Healthy"
            ).label("healthy_checks"),

            func.count(HealthCheck.id).filter(
                HealthCheck.health == "Unhealthy"
            ).label("unhealthy_checks"),

            func.avg(HealthCheck.response_time).label("average_response_time")
        )

        result = db.execute(query).one()

        total = result.total_checks
        healthy = result.healthy_checks
        unhealthy = result.unhealthy_checks
        avg_response_time = result.average_response_time

        health_percentage = (
            round((healthy / total) * 100, 2) if total > 0 else 0
        )

        return {
            "total_checks": total,
            "healthy_checks": healthy,
            "unhealthy_checks": unhealthy,
            "health_percentage": health_percentage,
            "average_response_time": (
                round(avg_response_time, 2)
                if avg_response_time is not None else 0
            )
        }

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while fetching health summary")

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch health summary. Please try again."
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error while fetching health summary")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )


@app.post("/check-multiple", status_code=201, response_model=list[CheckResponse])
def check_multiple_urls(
    request: MultipleURLRequest,
    db: Session = Depends(get_db)
):
    results = []

    try:
        for url in request.urls:
            url = str(url)

            result = check_url(url)
            results.append(result)

            service = db.execute(
                select(MonitoredService).where(
                    MonitoredService.url == url
                )
            ).scalar_one_or_none()

            if not service:
                service = MonitoredService(
                    name=url,
                    url=url
                )
                db.add(service)
                db.flush()

            health_check = HealthCheck(
                service_id=service.id,
                status_code=result["status_code"],
                health=result["health"],
                response_time=result["response_time"],
                checked_at=datetime.now(),
                error=result["error"]
            )

            db.add(health_check)

        db.commit()

        logger.info(
            f"Multiple health checks completed successfully. Total URLs checked: {len(results)}"
        )

        return results

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while inserting multiple health check records")

        raise HTTPException(
            status_code=500,
            detail="Unable to save health check records. Please try again."
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error while performing multiple health checks")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )


@app.put("/update/{id}", response_model=MessageResponse)
def update_health(
    request: UpdateHealthRequest,
    id: int = Path(ge=1),
    db: Session = Depends(get_db)
):
    try:
        health_check = db.get(HealthCheck, id)

        if not health_check:
            logger.warning(
                f"Update failed: Health check record ID={id} not found"
            )
            raise HTTPException(
                status_code=404,
                detail="Record not found!"
            )

        health_check.response_time = request.response_time

        db.commit()

        logger.info(
            f"Health check record updated successfully: ID={id}, New response time={request.response_time}"
        )

        return {"message": "Record updated successfully!"}

    except HTTPException:
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while updating health check record")

        raise HTTPException(
            status_code=500,
            detail="Unable to update health check record. Please try again."
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error while updating health check record")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )


@app.delete("/delete/{id}", response_model=MessageResponse)
def delete_health(
    id: int = Path(ge=1),
    db: Session = Depends(get_db)
):
    try:
        health_check = db.get(HealthCheck, id)

        if not health_check:
            logger.warning(
                f"Delete failed: Health check record ID={id} not found"
            )
            raise HTTPException(
                status_code=404,
                detail="Record not found!"
            )

        db.delete(health_check)
        db.commit()

        logger.info(
            f"Health check record deleted successfully: ID={id}"
        )

        return {"message": "Record deleted successfully!"}

    except HTTPException:
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while deleting health check record")

        raise HTTPException(
            status_code=500,
            detail="Unable to delete health check record. Please try again."
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error while deleting health check record")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)