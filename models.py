from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from database import Base


class Cart(Base):
    __tablename__ = "cart"

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(Integer, nullable=False)

    product_name = Column(String(255), nullable=False)

    price = Column(String(50), nullable=False)

    image = Column(String(500), nullable=True)

    quantity = Column(Integer, default=1)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )


class Contact(Base):
    __tablename__ = "contact"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(String(150), nullable=False)

    phone = Column(String(20), nullable=False)

    message = Column(Text, nullable=False)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )
class ServiceRequest(Base):
    __tablename__ = "service_requests"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False)
    phone = Column(String(20), nullable=False)
    car_model = Column(String(150), nullable=False)
    service_date = Column(String(50), nullable=False)
class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )

    password = Column(
        String(255),
        nullable=False
    )