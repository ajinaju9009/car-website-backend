from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import engine, get_db

from models import (
    Base,
    User,
    Cart,
    Contact,
    ServiceRequest
)

from schemas import (
    SignupRequest,
    LoginRequest,
    CartCreate,
    ContactCreate,
    ServiceRequestCreate
)

from auth import (
    hash_password,
    verify_password,
    create_access_token
)

import smtplib
from email.message import EmailMessage


# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(
    title="A1 Motors Car E-Commerce API"
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],

    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# CREATE TABLES
# =========================================================

Base.metadata.create_all(
    bind=engine
)


# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():

    return {
        "success": True,
        "message": "A1 Motors FastAPI is working"
    }


# =========================================================
# SIGNUP
# =========================================================

@app.post("/signup")
def signup(
    data: SignupRequest,
    db: Session = Depends(get_db)
):

    # -----------------------------------------------------
    # CHECK EMAIL
    # -----------------------------------------------------

    existing_user = (
        db.query(User)
        .filter(User.email == str(data.email))
        .first()
    )

    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )


    # -----------------------------------------------------
    # HASH PASSWORD USING ARGON2
    # -----------------------------------------------------

    hashed_password = hash_password(
        data.password
    )


    # -----------------------------------------------------
    # CREATE USER
    # -----------------------------------------------------

    new_user = User(
        name=data.name,
        email=str(data.email),
        password=hashed_password
    )


    try:

        db.add(new_user)

        db.commit()

        db.refresh(new_user)

    except Exception as error:

        db.rollback()

        print(
            "SIGNUP DATABASE ERROR:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to create account"
        )


    # -----------------------------------------------------
    # CREATE JWT TOKEN
    # -----------------------------------------------------

    access_token = create_access_token(
        new_user.id,
        new_user.email
    )


    return {

        "success": True,

        "message": "Signup successful",

        "access_token": access_token,

        "token_type": "bearer",

        "user": {

            "id": new_user.id,

            "name": new_user.name,

            "email": new_user.email

        }
    }


# =========================================================
# LOGIN
# =========================================================

@app.post("/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    # -----------------------------------------------------
    # FIND USER
    # -----------------------------------------------------

    user = (
        db.query(User)
        .filter(User.email == str(data.email))
        .first()
    )


    # -----------------------------------------------------
    # USER NOT FOUND
    # -----------------------------------------------------

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )


    # -----------------------------------------------------
    # VERIFY ARGON2 PASSWORD
    # -----------------------------------------------------

    password_correct = verify_password(
        data.password,
        user.password
    )


    if not password_correct:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )


    # -----------------------------------------------------
    # CREATE JWT
    # -----------------------------------------------------

    access_token = create_access_token(
        user.id,
        user.email
    )


    return {

        "success": True,

        "message": "Login successful",

        "access_token": access_token,

        "token_type": "bearer",

        "user": {

            "id": user.id,

            "name": user.name,

            "email": user.email

        }
    }


# =========================================================
# ADD CART
# =========================================================

@app.post("/cart")
def add_cart(
    product: CartCreate,
    db: Session = Depends(get_db)
):

    try:

        # -------------------------------------------------
        # CHECK EXISTING PRODUCT
        # -------------------------------------------------

        existing_cart = (
            db.query(Cart)
            .filter(
                Cart.product_id == product.product_id
            )
            .first()
        )


        # -------------------------------------------------
        # UPDATE EXISTING CART
        # -------------------------------------------------

        if existing_cart:

            existing_cart.quantity += product.quantity

            db.commit()

            db.refresh(existing_cart)


            return {

                "success": True,

                "message": "Product quantity updated",

                "cart": {

                    "id": existing_cart.id,

                    "product_id":
                        existing_cart.product_id,

                    "product_name":
                        existing_cart.product_name,

                    "price":
                        existing_cart.price,

                    "image":
                        existing_cart.image,

                    "quantity":
                        existing_cart.quantity
                }
            }


        # -------------------------------------------------
        # CREATE NEW CART
        # -------------------------------------------------

        cart = Cart(

            product_id=product.product_id,

            product_name=product.product_name,

            price=product.price,

            image=product.image,

            quantity=product.quantity
        )


        db.add(cart)

        db.commit()

        db.refresh(cart)


        return {

            "success": True,

            "message": "Product added to cart",

            "cart": {

                "id": cart.id,

                "product_id":
                    cart.product_id,

                "product_name":
                    cart.product_name,

                "price":
                    cart.price,

                "image":
                    cart.image,

                "quantity":
                    cart.quantity
            }
        }


    except Exception as error:

        db.rollback()

        print(
            "ADD CART ERROR:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =========================================================
# GET CART
# =========================================================

@app.get("/cart")
def get_cart(
    db: Session = Depends(get_db)
):

    try:

        carts = (
            db.query(Cart)
            .order_by(Cart.id.desc())
            .all()
        )


        return {

            "success": True,

            "count": len(carts),

            "cart": [

                {

                    "id": item.id,

                    "product_id":
                        item.product_id,

                    "product_name":
                        item.product_name,

                    "price":
                        item.price,

                    "image":
                        item.image,

                    "quantity":
                        item.quantity
                }

                for item in carts
            ]
        }


    except Exception as error:

        print(
            "GET CART ERROR:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =========================================================
# DELETE CART
# =========================================================

@app.delete("/cart/{cart_id}")
def delete_cart(
    cart_id: int,
    db: Session = Depends(get_db)
):

    cart = (
        db.query(Cart)
        .filter(Cart.id == cart_id)
        .first()
    )


    if not cart:

        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )


    db.delete(cart)

    db.commit()


    return {

        "success": True,

        "message": "Cart item deleted"
    }


# =========================================================
# INCREASE CART QUANTITY
# =========================================================

@app.put("/cart/{cart_id}/increase")
def increase_quantity(
    cart_id: int,
    db: Session = Depends(get_db)
):

    cart = (
        db.query(Cart)
        .filter(Cart.id == cart_id)
        .first()
    )


    if not cart:

        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )


    cart.quantity += 1

    db.commit()

    db.refresh(cart)


    return {

        "success": True,

        "quantity": cart.quantity
    }


# =========================================================
# DECREASE CART QUANTITY
# =========================================================

@app.put("/cart/{cart_id}/decrease")
def decrease_quantity(
    cart_id: int,
    db: Session = Depends(get_db)
):

    cart = (
        db.query(Cart)
        .filter(Cart.id == cart_id)
        .first()
    )


    if not cart:

        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )


    # -----------------------------------------------------
    # DECREASE
    # -----------------------------------------------------

    if cart.quantity > 1:

        cart.quantity -= 1

        db.commit()

        db.refresh(cart)


        return {

            "success": True,

            "quantity": cart.quantity
        }


    # -----------------------------------------------------
    # REMOVE PRODUCT
    # -----------------------------------------------------

    db.delete(cart)

    db.commit()


    return {

        "success": True,

        "message": "Product removed from cart",

        "quantity": 0
    }


# =========================================================
# CONTACT
# =========================================================

@app.post("/contact")
def contact_form(
    data: ContactCreate,
    db: Session = Depends(get_db)
):

    # -----------------------------------------------------
    # SAVE CONTACT TO DATABASE
    # -----------------------------------------------------

    try:

        contact = Contact(

            name=data.name,

            email=str(data.email),

            phone=data.phone,

            message=data.message
        )


        db.add(contact)

        db.commit()

        db.refresh(contact)


    except Exception as error:

        db.rollback()

        print(
            "CONTACT DATABASE ERROR:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to save contact"
        )


    # =====================================================
    # EMAIL SETTINGS
    # =====================================================

    sender_email = "your-email@gmail.com"

    receiver_email = "your-email@gmail.com"

    gmail_app_password = "YOUR_GMAIL_APP_PASSWORD"


    # -----------------------------------------------------
    # SEND EMAIL
    # -----------------------------------------------------

    try:

        email = EmailMessage()


        email["Subject"] = (
            "New Customer Message - A1 Motors"
        )


        email["From"] = sender_email

        email["To"] = receiver_email

        email["Reply-To"] = str(
            data.email
        )


        email.set_content(

            f"""
AJ MOTORS
NEW CUSTOMER MESSAGE

Name:
{data.name}

Email:
{data.email}

Phone:
{data.phone}

Message:
{data.message}
"""
        )


        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465
        ) as smtp:

            smtp.login(
                sender_email,
                gmail_app_password
            )

            smtp.send_message(email)


        return {

            "success": True,

            "message":
                "Contact saved and email sent",

            "id": contact.id
        }


    except Exception as error:

        print(
            "EMAIL ERROR:",
            error
        )


        return {

            "success": True,

            "message":
                "Contact saved, but email could not be sent",

            "id": contact.id
        }


# =========================================================
# SERVICE REQUEST
# =========================================================

@app.post("/service-request")
def create_service_request(
    data: ServiceRequestCreate,
    db: Session = Depends(get_db)
):

    # =====================================================
    # SAVE SERVICE REQUEST TO MYSQL
    # =====================================================

    try:

        service = ServiceRequest(

            name=data.name,

            email=str(data.email),

            phone=data.phone,

            car_model=data.car_model,

            service_date=data.service_date
        )


        db.add(service)

        db.commit()

        db.refresh(service)


        print(
            "SERVICE SAVED:",
            service.id
        )


    except Exception as error:

        db.rollback()

        print(
            "DATABASE ERROR:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to save service request"
        )


    # =====================================================
    # EMAIL SETTINGS
    # =====================================================

    sender_email = "your-email@gmail.com"

    receiver_email = "your-email@gmail.com"

    gmail_app_password = "YOUR_GMAIL_APP_PASSWORD"


    # =====================================================
    # CREATE EMAIL
    # =====================================================

    try:

        email = EmailMessage()


        email["Subject"] = (
            "New Service Request - A1 Motors"
        )


        email["From"] = sender_email

        email["To"] = receiver_email

        email["Reply-To"] = str(
            data.email
        )


        email.set_content(

            f"""
AJ MOTORS
NEW SERVICE REQUEST

=================================

SERVICE ID:
{service.id}

CUSTOMER DETAILS
=================================

Name:
{data.name}

Email:
{data.email}

Phone:
{data.phone}

Car Model:
{data.car_model}

Service Date:
{data.service_date}

=================================

This service request was submitted
from the A1 Motors website.
"""
        )


        # -------------------------------------------------
        # SEND EMAIL
        # -------------------------------------------------

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465
        ) as smtp:

            smtp.login(
                sender_email,
                gmail_app_password
            )

            smtp.send_message(email)


        print(
            "EMAIL SENT SUCCESSFULLY"
        )


        return {

            "success": True,

            "message":
                "Service request saved to XAMPP and email sent successfully",

            "id": service.id
        }


    except Exception as error:

        print(
            "EMAIL ERROR:",
            error
        )


        return {

            "success": True,

            "message":
                "Service request saved to XAMPP, but email could not be sent",

            "id": service.id
        }