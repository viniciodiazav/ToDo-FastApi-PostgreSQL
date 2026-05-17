from fastapi import APIRouter, HTTPException, Depends
from database import db_dependency
from models import Todo
from request import TodoRequest
from starlette import status
from .auth import getCurrentUser
from typing import Annotated

router = APIRouter()

userDependency = Annotated[dict, Depends(getCurrentUser)]

@router.get("/todos", status_code=status.HTTP_200_OK)
def getAllTodos(db: db_dependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    todos = db.query(Todo).filter(Todo.owner_id == user.get("id")).all()
    if todos is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No todos found")
    return todos

@router.get("/todos/{todo_id}", status_code=status.HTTP_200_OK)
def getTodo(todo_id: int, db: db_dependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    todo = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user.get("id")).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return todo

@router.post("/todos", status_code=status.HTTP_201_CREATED)
def createTodo(request: TodoRequest, db: db_dependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    todo = Todo(**request.model_dump(), owner_id=user.get("id"))
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo

@router.put("/todos/{todo_id}", status_code=status.HTTP_200_OK)
def updateTodo(todo_id: int, request: TodoRequest, db: db_dependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    todo = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user.get("id")).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    todo.title = request.title
    todo.description = request.description
    todo.priority = request.priority
    todo.completed = request.completed
    db.commit()
    db.refresh(todo)
    return todo

@router.delete("/todos/{todo_id}", status_code=status.HTTP_200_OK)
def deleteTodo(todo_id: int, db: db_dependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    todo = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user.get("id")).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user.get("id")).delete()
    db.commit()
    return todo;