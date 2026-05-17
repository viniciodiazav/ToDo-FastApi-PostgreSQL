from fastapi import APIRouter, HTTPException, Depends
from request import UserRequest
from database import db_dependency
from models import Users
from starlette import status
from passlib.context import CryptContext
from typing import Annotated
from datetime import timedelta, datetime, timezone
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from pydantic import BaseModel

SECRET_KEY = "123"
ALGORITHM = "HS256"



router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

cryptContext = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/login")

class Token(BaseModel):
    access_token : str
    token_type : str

def authenticateUser(username: str, password: str, db: db_dependency):
    user = db.query(Users).filter(Users.username == username).first()
    if user is None:
        return False
    if not cryptContext.verify(password, user.hashed_password):
        return False
    return user

def createToken(username: str, user_id: int, role: str, expires_delta: timedelta):
    encode = {
        "sub" : username,
        "id" : user_id,
        "role" : role
    }
    expire = datetime.now(timezone.utc) + expires_delta
    encode.update({"exp" : expire})
    encoded_jwt = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def getCurrentUser(token: Annotated[str, Depends(oauth2_bearer)], db: db_dependency):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        id: int = payload.get("id")
        role: str = payload.get("role")
        if username is None or id is None or role is None:
            raise credentials_exception
        return {"username": username, "id": id, "role": role}
    except Exception as e:
        raise credentials_exception

@router.post("/", status_code=status.HTTP_201_CREATED)
async def createUser(request: UserRequest, db: db_dependency):
    user = Users(
        first_name=request.first_name,
        last_name=request.last_name,
        email=request.email,
        role=request.role,
        username=request.username,
        hashed_password=cryptContext.hash(request.password),
        is_active=request.is_active
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/login", status_code=status.HTTP_200_OK, response_model=Token)
async def loginUser(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    user = authenticateUser(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = createToken(form_data.username, user.id, user.role, timedelta(minutes=10))
    return {
        "access_token" : token,
        "token_type" : "bearer"
    }
