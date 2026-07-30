from pydantic import BaseModel, EmailStr
from datetime import date


# =========================================================
# CART
# =========================================================

class CartCreate(BaseModel):
    product_id: int
    product_name: str
    price: str
    image: str
    quantity: int = 1


# =========================================================
# CONTACT
# =========================================================

class ContactCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    message: str


# =========================================================
# SERVICE REQUEST
# =========================================================

class ServiceRequestCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    car_model: str
    service_date: date
class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


# =========================================================
# LOGIN
# =========================================================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str