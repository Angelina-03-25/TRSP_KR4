from fastapi import APIRouter, HTTPException
from typing import Dict, List
from app import schemas
from app.exceptions import CustomExceptionA

router = APIRouter(prefix="/users", tags=["users"])

# In-memory storage for users (for testing)
user_db: Dict[int, dict] = {}
user_id_counter = 1

@router.post("/register", response_model=schemas.User, status_code=201)
def register_user(user: schemas.User):
    global user_id_counter
    
    # Custom validation
    if "admin" in user.username.lower():
        raise CustomExceptionA(detail="Username cannot contain 'admin'")
    
    if user.age < 18:
        raise HTTPException(status_code=400, detail="Age must be at least 18")
    
    user_dict = user.model_dump()
    user_dict["id"] = user_id_counter
    user_db[user_id_counter] = user_dict
    user_id_counter += 1
    
    return user_dict

@router.get("/{user_id}", response_model=schemas.User)
def get_user(user_id: int):
    if user_id not in user_db:
        raise HTTPException(status_code=404, detail="User not found")
    return user_db[user_id]

@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int):
    if user_id not in user_db:
        raise HTTPException(status_code=404, detail="User not found")
    del user_db[user_id]
    return None

@router.get("/", response_model=List[schemas.User])
def get_all_users():
    return list(user_db.values())