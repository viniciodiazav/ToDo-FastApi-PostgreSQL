from pydantic import BaseModel, Field
from typing import Optional

class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3)
    priority: Optional[int] = Field(default=1, gt=0, lt=6)
    completed: Optional[bool] = Field(default=False)

    model_config = {
        'json_schema_extra' : {
            'example' : {
                'title' : 'Title of the todo',
                'description' : 'Description of the todo',
                'priority' : 1,
                'completed' : False
            }
        }
    }

class UserRequest(BaseModel):
    first_name: str = Field(min_length=1)
    last_name: Optional[str] = Field(default=None, min_length=1)
    email: str = Field(min_length=3)
    role: Optional[str] = Field(default="user", min_length=3)
    username: str = Field(min_length=3)
    password: str = Field(min_length=6)
    is_active: Optional[bool] = Field(default=True)

    model_config = {
        'json_schema_extra' : {
            'example' : {
                'first_name' : 'first name',
                'last_name' : 'last name',
                'email' : 'example@example.com',
                'role' : 'user',
                'username' : 'username',
                'password' : 'password',
                'is_active' : True
            }
        }
    }

class ChangePasswordRequest(BaseModel):
    oldPassword: str = Field(min_length=6)
    newPassword: str = Field(min_length=6)

    model_config = {
        'json_schema_extra' : {
            'example' : {
                'oldPassword' : 'password',
                'newPassword' : 'new_password'
            }
        }
    }