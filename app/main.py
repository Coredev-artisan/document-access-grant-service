from fastapi import FastAPI
from app.api.routes import router as grants_router

app = FastAPI(
    title="Document Access Grant Service",
    description="A simple API to manage document access grants",
    version="1.0.0"
)

app.include_router(grants_router)
