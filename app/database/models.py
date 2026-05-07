from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.engine import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=False)
    is_premium = Column(Boolean, default=False)
    premium_until = Column(DateTime, nullable=True)
    daily_count = Column(Integer, default=0)
    daily_reset = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversions = relationship("Conversion", back_populates="user")
    payments = relationship("Payment", back_populates="user")


class Conversion(Base):
    __tablename__ = "conversions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    original_filename = Column(String)
    original_format = Column(String)
    mode = Column(String)
    svg_path = Column(String, nullable=True)
    preview_path = Column(String, nullable=True)
    zip_path = Column(String, nullable=True)
    file_size_original = Column(Integer)
    file_size_svg = Column(Integer, nullable=True)
    processing_time = Column(Float, nullable=True)
    status = Column(String, default="pending") # pending, processing, done, failed
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="conversions")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    telegram_payment_charge_id = Column(String, unique=True, index=True)
    amount_stars = Column(Integer)
    payload = Column(String)
    status = Column(String, default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="payments")
