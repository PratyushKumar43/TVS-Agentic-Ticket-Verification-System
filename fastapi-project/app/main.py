from fastapi import FastAPI
from app.database import engine
from app.models import Base
from app.routers import items

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI Project", version="1.0.0")

# Include routers
app.include_router(items.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Welcome to FastAPI with PostgreSQL and Redis!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}