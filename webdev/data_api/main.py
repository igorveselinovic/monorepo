import os
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select

app = FastAPI()

sqlite_db_path = os.getenv("SQLITE_DB_PATH")
sqlite_url = f"sqlite:///{sqlite_db_path}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

class MartUsageEvents(SQLModel, table=True):
    __tablename__ = "mart_usage_events"

    usage_event_id: int = Field(default=None, primary_key=True)
    usage_event_start_unix_timestamp: int
    usage_event_start_timestamp: str
    usage_event_start_timestamp_local: str
    usage_event_end_unix_timestamp: int
    usage_event_end_timestamp: str
    usage_event_end_timestamp_local: str
    usage_event_duration_nanoseconds: int
    usage_event_duration_milliseconds: int
    usage_event_duration_seconds: float
    usage_event_duration_minutes: float
    usage_event_duration_hours: float
    app_name: float
    app_package_name: float
    app_class_name: float

class MartUnlockEvents(SQLModel, table=True):
    __tablename__ = "mart_unlock_events"

    unlock_event_id: int = Field(default=None, primary_key=True)
    unlock_event_unix_timestamp: int
    unlock_event_timestamp: str
    unlock_event_timestamp_local: str


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/usage_events/", response_model=list[MartUsageEvents])
def read_usage_events(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
):
    usage_events = session.exec(select(MartUsageEvents).offset(offset).limit(limit)).all()
    return usage_events


@app.get("/usage_events/{usage_event_id}", response_model=MartUsageEvents)
def read_hero(usage_event_id: int, session: SessionDep):
    usage_event = session.get(MartUsageEvents, usage_event_id)
    if not usage_event:
        raise HTTPException(status_code=404, detail="Usage event not found")
    return usage_event


@app.get("/unlock_events/", response_model=list[MartUnlockEvents])
def read_unlock_events(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
):
    unlock_events = session.exec(select(MartUnlockEvents).offset(offset).limit(limit)).all()
    return unlock_events


@app.get("/unlock_events/{unlock_event_id}", response_model=MartUnlockEvents)
def read_hero(unlock_event_id: int, session: SessionDep):
    unlock_event = session.get(MartUnlockEvents, unlock_event_id)
    if not unlock_event:
        raise HTTPException(status_code=404, detail="Unlock event not found")
    return unlock_event
