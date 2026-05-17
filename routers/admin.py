from fastapi import APIRouter, HTTPException, Depends
from database import db_dependency
from models import Todo, Users
from request import TodoRequest, UserRequest
from starlette import status
from .auth import getCurrentUser
from typing import Annotated

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

userDependency = Annotated[dict, Depends(getCurrentUser)]

@router.get("/todo", status_code=status.HTTP_200_OK)
def getall(db: db_dependency, user: userDependency):
    if user is None or user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return db.query(Todo).all()

@router.delete("/todo/{todo_id}", status_code=status.HTTP_200_OK)
def delete_todo(todo_id: int, db: db_dependency, user: userDependency):
    if user is None or user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    db.query(Todo).filter(Todo.id == todo_id).delete()
    db.commit()
    return todo