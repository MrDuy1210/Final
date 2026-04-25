import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.database import engine, Base
from app.routes.auth_routes import router as auth_router
from app.routes.drawing_routes import router as drawing_router

# Create tables
Base.metadata.create_all(bind=engine)

# Create upload directory
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="Drawing App API",
    description="Backend API cho ung dung Ve Tranh",
    version="1.0.0",
)

# CORS — regex matches localhost/127.0.0.1 on any port (Flutter web uses random port)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for uploads
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Routes
app.include_router(auth_router, prefix="/api/v1")
app.include_router(drawing_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "Drawing App API", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
