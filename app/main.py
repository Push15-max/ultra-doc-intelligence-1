from fastapi import FastAPI
from app.api.routes import router
from app.services import database

app = FastAPI(title="Ultra Doc Intelligence API (Gemini)")

@app.on_event("startup")
def startup_event():
    database.init_db() 

app.include_router(router)


