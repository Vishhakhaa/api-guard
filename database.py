
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from models import HealthCheck, MonitoredService
from sqlalchemy import select
from schemas import HealthCheckResponse

from sqlalchemy.orm import sessionmaker

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured in .env")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

if __name__ == "__main__":
    session = SessionLocal()

    try:
        check = session.get(HealthCheck, 39)

        if check:
            response = HealthCheckResponse.model_validate(check)
            print(response)
            print(type(response))
        # services = session.execute(
        #     select(MonitoredService)
        # ).scalars().all()

        # for service in services:
        #     print(f"\nService: {service.name}")
        #     print(f"URL: {service.url}")
        #     print(f"Total checks: {len(service.health_checks)}")

        #     for check in service.health_checks:
        #         print(check.id, check.health, check.response_time)

    finally:
        session.close()