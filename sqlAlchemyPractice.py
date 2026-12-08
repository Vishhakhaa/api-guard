from datetime import datetime

from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import HealthCheck, MonitoredService
from sqlalchemy import text, select, or_, func, update, delete, insert
from sqlalchemy.orm import joinedload, selectinload


DATABASE_URL = "postgresql+psycopg://postgres:vishakha@localhost:5432/api_health_monitor"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

with SessionLocal() as session:
    # query=select(HealthCheck) 
    # query=select(HealthCheck).where(HealthCheck.id==6)
    # query=select(HealthCheck).where(HealthCheck.health=='Healthy', HealthCheck.response_time<1)
    # query = select(HealthCheck).order_by(desc(HealthCheck.response_time))
    # query = select(HealthCheck).order_by(HealthCheck.id).limit(3)
    # query = select(HealthCheck).order_by(HealthCheck.id).limit(5).offset(5)
    # query = select(func.count()).select_from(HealthCheck) 
    # query = select(func.avg(HealthCheck.response_time)).select_from(HealthCheck) 
    # query = select(func.max(HealthCheck.response_time)).select_from(HealthCheck) 
    # query = select(func.min(HealthCheck.response_time)).select_from(HealthCheck) 
    # query = select(HealthCheck.health, func.count()).group_by(HealthCheck.health)
    # query = update(HealthCheck).where(HealthCheck.id==6).values(error="Updated using SQLAlchemy")
    # query = delete(HealthCheck).where(HealthCheck.id==6)
    # new_check = HealthCheck(
    #     url="https://www.example.com",
    #     status_code=200,
    #     health="Healthy",
    #     response_time=0.5,
    #     checked_at=datetime(2023, 8, 1, 12, 0, 0),
    #     error=None
    # )
    # session.add(new_check)
    # try:
    #     session.commit()
    #     session.refresh(new_check)
    #     print(f"Inserted record ID: {new_check.id}")
    # except Exception as e:
    #     session.rollback()
    #     print("Insert failed:", e)

    try:
        # TASK 2
        # service = MonitoredService(
        #     name="GitHub",
        #     url="https://github.com/"
        # )
        # check1 = HealthCheck(
        #     status_code=200,
        #     health="Healthy",
        #     response_time=0.45,
        #     checked_at=datetime.now(),
        #     error=None,
        #     service=service
        # )
        # check2 = HealthCheck(
        #     status_code=503,
        #     health="Unhealthy",
        #     response_time=2.5,
        #     checked_at=datetime.now(),
        #     error="Server Error",
        #     service=service
        # )
        
        # session.add(service)
        # session.add_all([check1, check2])

        # session.commit()

        # session.refresh(service)
        # session.refresh(check1)
        # session.refresh(check2)

        # print("Service ID:", service.id)
        # print("Check 1 ID:", check1.id)
        # print("Check 2 ID:", check2.id)
        # print("Check 1 Service ID:", check1.service_id)
        # print("Check 2 Service ID:", check2.service_id)

        # service = session.get(MonitoredService, 13)
       

        # if service:
            # print(f"Service Name: {service.name}")
            # print(f"Service URL: {service.url}")
            # print(f"Number of Health Checks: {len(service.health_checks)}")

            # for check in service.health_checks:
            #     print(check.id, check.health, check.response_time)

        # print("GitHub service and health checks inserted successfully!")

    #     check = session.get(HealthCheck, 39)
    #     if check:
    #         print(check.health)
    #         print(check.service.name)
    #         print(check.service.url)
    #     else:
    #         print("HealthCheck with ID 39 not found.")

    # TASK 3
    #     query = select(HealthCheck).join(HealthCheck.service)
    #     result = session.execute(query)
    #     records = result.scalars().all()
    #     print(f"Found Records: {records}")
    #     for record in records:
    #         print(f"ID: {record.id}, Health: {record.health}, Response Time: {record.response_time}, Service Name: {record.service.name}, Service URL: {record.service.url}")

    # except Exception as e:
    #     session.rollback()
    #     print("Insert failed:", e)

    # TASK 4
        # query = select(HealthCheck, MonitoredService).join(HealthCheck.service)
        # query = select(HealthCheck, MonitoredService).join(HealthCheck.service).where(HealthCheck.health == "Unhealthy")

        # result = session.execute(query)
        # records = result.all()

        # for check, service in records:
        #     print(
        #         f"Check ID: {check.id}, "
        #         f"Health: {check.health}, "
        #         f"Service: {service.name}"
        # )
    # TASK 5 EAGAR LOADING
        # query = select(HealthCheck).options(
        #     joinedload(HealthCheck.service)
        # )

        # result = session.execute(query)
        # records = result.scalars().all()

        # for record in records:
        #     print(record.id, record.health, record.service.name)

    # TASK 6
        # query = select(HealthCheck).options(
        #     selectinload(HealthCheck.service)
        # )

        # result = session.execute(query)
        # records = result.scalars().all()

        # for record in records:
        #     print(record.id, record.health, record.service.name if record.service else "No service")

        # TASK 7 REVERSE RELATIONSHIP
        query = select(MonitoredService).options(
            selectinload(MonitoredService.health_checks)
        )

        result = session.execute(query)
        services = result.scalars().all()

        for service in services:
            print(f"\nService: {service.name}")
            print(f"URL: {service.url}")
            print(f"Total checks: {len(service.health_checks)}")

            for check in service.health_checks:
                print(check.id, check.health, check.response_time)

    # TASK INITIAL BEGINNER
    # try:
    #     service = session.get(MonitoredService, 1)
    #     if service:
    #         print(f"Service Name: {service.name}")
    #         print(f"Service URL: {service.url}")
    #         print(f"Number of Health Checks: {len(service.health_checks)}")
    #     else:
    #         print("MonitoredService with ID 1 not found.")
    except Exception as e:
        print("MonitoredService with ID 1 not found.")
    



# result = session.execute(query)
# records = result.scalars().all()
# foundRecord=result.scalars().first() 
# print(f"Found Record: {records}")
# for record in records:
#     print(f"ID: {record.id}, URL: {record.url}, Status Code: {record.status_code}, Health: {record.health}, Response Time: {record.response_time}, Checked At: {record.checked_at}, Error: {record.error}")
# print(HealthCheck.__tablename__)
# session.close()

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("Database connected successfully!")
except Exception as e:
    print("Database connection failed:", e)