import json
import os
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class User(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    address: str
    mobile: int

here = os.path.dirname(os.path.abspath(__file__))
filename = os.path.join(here, 'user.json')

# Hàm hỗ trợ lưu dữ liệu giữ nguyên cấu trúc {"user": [...]} và hỗ trợ tiếng Việt
def save_users(users_list: list):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump({"user": users_list}, f, indent=4, ensure_ascii=False)

# Đọc dữ liệu ban đầu
with open(filename, 'r', encoding='utf-8') as f:
    user = json.load(f)['user']


@app.get('/users/')
def get_all_users():
    return user


@app.get('/users/{u_id}', status_code=200)
def get_user(u_id: int):
    user_obj = [u for u in user if u['id'] == u_id]
    if not user_obj:
        raise HTTPException(status_code=404, detail=f"User with ID {u_id} not found")
    return user_obj[0]


@app.post('/users', status_code=201)
def new_user(user_obj: User):
    # Tránh lỗi ValueError nếu danh sách user đang rỗng
    u_id = max([u['id'] for u in user], default=0) + 1
    
    created_user = {
        "id": u_id,
        "name": user_obj.name,
        "email": user_obj.email,
        "address": user_obj.address,
        "mobile": user_obj.mobile
    }
    user.append(created_user)
    save_users(user)
    return created_user


@app.delete('/users/{u_id}', status_code=200)
def delete_user(u_id: int):
    user_list = [u for u in user if u['id'] == u_id]
    if not user_list:
        raise HTTPException(status_code=404, detail=f"There is no user ID with ID {u_id}")
    
    user.remove(user_list[0])
    save_users(user)
    return {"message": f"Deleted user with ID {u_id}"}


@app.put('/users', status_code=200)
def change_user(user_obj: User):
    if user_obj.id is None:
        raise HTTPException(status_code=400, detail="User ID is required for update")

    for index, u in enumerate(user):
        if u['id'] == user_obj.id:
            updated_user = {
                "id": user_obj.id,
                "name": user_obj.name,
                "email": user_obj.email,
                "address": user_obj.address,
                "mobile": user_obj.mobile
            }
            user[index] = updated_user
            save_users(user)
            return updated_user

    raise HTTPException(status_code=404, detail=f"User with ID {user_obj.id} does not exist")
