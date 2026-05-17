from fastapi import APIRouter, HTTPException, Depends
from database import db_dependency
from models import Users
from request import ChangePasswordRequest
from starlette import status
from .auth import getCurrentUser, cryptContext
from typing import Annotated

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

userDependency = Annotated[dict, Depends(getCurrentUser)]

@router.get("/me", status_code=status.HTTP_200_OK)
def getall(db: db_dependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return db.query(Users).filter(Users.id == user.get("id")).first()

@router.put("/change-password", status_code=status.HTTP_200_OK)
def changePassword(request: ChangePasswordRequest, db: db_dependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    user = db.query(Users).filter(Users.id == user.get("id")).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if not cryptContext.verify(request.oldPassword, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if request.newPassword == request.oldPassword:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password is same as old password")
    user.hashed_password =cryptContext.hash(request.newPassword)
    db.commit()
    db.refresh(user)
    return user;