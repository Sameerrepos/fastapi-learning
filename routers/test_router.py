from fastapi import APIRouter, Depends
from app.services.user_service import UserService

router = APIRouter()

def get_user_service():
    return UserService()

@router.get("/test")
def test(service: UserService = Depends(get_user_service)):
    return {
        "message": service.get_message()
    }