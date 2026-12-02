from fastapi import FastAPI

app = FastAPI(
    title="Progress Tracker API",
    description="Backend API for Progress Tracker Web and Android Applications",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "success": True,
        "message": "Welcome to Progress Tracker API",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "success": True,
        "status": "healthy",
        "message": "Progress Tracker Backend is running"
    }