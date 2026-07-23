from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user_model import UserModel
from app.schemas.user_schema import User, UserResponse

from app.services.auth_service import hash_password

from app.schemas.user_schema import LoginRequest
from app.services.jwt_service import create_access_token
from app.services.auth_service import verify_password

from app.services.jwt_service import get_current_user
from app.services.jwt_service import admin_required
from fastapi.security import OAuth2PasswordRequestForm

from jose import jwt, JWTError

from app.schemas.user_schema import RefreshTokenRequest
from fastapi import APIRouter, Depends
from app.services.jwt_service import (
    create_access_token,
    create_refresh_token,
    SECRET_KEY,
    ALGORITHM
)
router = APIRouter(
    tags=["Users"]
)

@router.get("/profile")

def profile(
    current_user = Depends(get_current_user)
):

    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email
    }

@router.get("/admin")
def admin_dashboard(
    current_user=Depends(admin_required)
):

    return {
        "message": "Welcome Admin"
    }


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    user = (
        db.query(UserModel)
        .filter(UserModel.email == form_data.username)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    if not verify_password(
        form_data.password,
        user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    access_token = create_access_token(
        {"sub": user.email}
    )

    refresh_token = create_refresh_token(
        {"sub": user.email}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }



@router.post("/refresh-token")
def refresh_token(
    request: RefreshTokenRequest
):

    try:

        payload = jwt.decode(
            request.refresh_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email = payload.get("sub")

        new_access_token = create_access_token(
            {"sub": email}
        )

        return {
            "access_token": new_access_token,
            "token_type": "bearer"
        }

    except JWTError:

        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )
# Get All Users
@router.get(
    "/users",
    response_model=list[UserResponse]
)
def get_users(
    db: Session = Depends(get_db)
):

    users = db.query(UserModel).all()

    return users


# Get Single User
@router.get(
    "/users/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db)
):

    user = (
        db.query(UserModel)
        .filter(UserModel.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


# Create User
@router.post(
    "/users",
    response_model=UserResponse,
    status_code=201
)
def create_user(
    user: User,
    db: Session = Depends(get_db)
):
    new_user = UserModel(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# Update User
@router.put(
    "/users/{user_id}",
    response_model=UserResponse
)
def update_user(
    user_id: int,
    user: User,
    db: Session = Depends(get_db)
):

    existing_user = (
        db.query(UserModel)
        .filter(UserModel.id == user_id)
        .first()
    )

    if not existing_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    existing_user.name = user.name
    existing_user.email = user.email
    existing_user.password = user.password

    db.commit()
    db.refresh(existing_user)

    return existing_user


# Delete User
@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):

    user = (
        db.query(UserModel)
        .filter(UserModel.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    db.delete(user)
    db.commit()

    return {
        "message": "User deleted successfully"
    }