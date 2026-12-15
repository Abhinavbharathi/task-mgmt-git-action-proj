import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Boolean, Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool

# Use DATABASE_URL if provided; otherwise fall back to in-memory SQLite
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    # Normalize postgres:// to postgresql:// for SQLAlchemy compatibility
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
else:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


# Database table
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    completed = Column(Boolean, default=False, nullable=False)


# API request and response models
class TaskCreate(BaseModel):
    title: str


class TaskResponse(BaseModel):
    id: int
    title: str
    completed: bool

    model_config = ConfigDict(from_attributes=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Task Management API", lifespan=lifespan)

# Allow Angular frontend requests (restrict allow_origins to your Vercel frontend URL in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Task Management API is running!",
        "database": "configured" if DATABASE_URL else "in-memory fallback",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# Get all tasks
@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks():
    db = SessionLocal()
    try:
        return db.query(Task).order_by(Task.id).all()
    finally:
        db.close()


# Add a task
@app.post("/tasks", response_model=TaskResponse)
def add_task(task_data: TaskCreate):
    title = task_data.title.strip()

    if not title:
        raise HTTPException(status_code=400, detail="Task title cannot be empty")

    db = SessionLocal()
    try:
        new_task = Task(title=title, completed=False)
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        return new_task
    finally:
        db.close()


# Toggle task completion
@app.patch("/tasks/{task_id}/toggle", response_model=TaskResponse)
def toggle_task(task_id: int):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()

        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")

        task.completed = not task.completed
        db.commit()
        db.refresh(task)

        return task
    finally:
        db.close()


# Delete a task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()

        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")

        db.delete(task)
        db.commit()

        return {"message": "Task deleted successfully"}
    finally:
        db.close()
        
