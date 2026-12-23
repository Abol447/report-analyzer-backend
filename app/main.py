from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from fastapi.middleware.cors import CORSMiddleware
from app.api.routers.auth import router as auth_router

from app.core.config import settings
from app.core.database import engine
from app.api.routers.documents import router as document_router
from app.api.routers.user import router as user_router
from app.api.routers.ocr import router as ocr_router
from app.api.routers.interest_assessment import router as interest_assessment_router

app = FastAPI(title="Report Analyzer API", version="1.0.0", debug=settings.DEBUG)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.CORS_ORIGINS,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(auth_router)


@app.get("/")
def root():
    return {"message": "Report Analyzer API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/database")
def database_health_check():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"database": "connected", "status": "healthy"}

    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database connection failed")


app.include_router(document_router)
app.include_router(user_router)

app.include_router(ocr_router)
app.include_router(interest_assessment_router)

from app.api.routers.career import router as career_router
app.include_router(career_router)
