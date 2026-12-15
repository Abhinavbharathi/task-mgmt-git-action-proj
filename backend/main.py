from fastapi import FastAPI

app = FastAPI(title="Task Management API")


@app.get("/")
def home():
    return {
        "message": "Task Management Backend is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
