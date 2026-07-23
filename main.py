from fastapi import FastAPI
from app.routers.user_router import router
from app.database.database import engine
from app.models.user_model import UserModel

app = FastAPI()

UserModel.metadata.create_all(bind=engine)

app.include_router(router)

@app.get("/")
def home():
    return {"message": "FastAPI Running"}