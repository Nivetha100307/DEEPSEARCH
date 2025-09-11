# app/models.py
from sqlalchemy import (Column, Integer, String, LargeBinary, DateTime, Boolean, Text)
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # HR, Finance, Admin
    totp_secret = Column(String, nullable=True)  # if set -> require TOTP

class FileMeta(Base):
    __tablename__ = "files"
    id = Column(Integer, primary_key=True)
    filename = Column(String, nullable=False)
    storage_path = Column(String, nullable=False)  # path to encrypted blob
    wrapped_dek = Column(String, nullable=False)   # base64
    nonce = Column(String, nullable=False)         # base64
    key_version = Column(String, nullable=False, default="v1")
    allowed_roles = Column(String, nullable=False) # comma separated, e.g., "HR,Admin"
    uploaded_by = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit"
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    user = Column(String, nullable=False)
    action = Column(String, nullable=False)
    file_id = Column(Integer, nullable=True)
    result = Column(String, nullable=False)
    details = Column(Text, nullable=True)

# DB setup
engine = create_engine("sqlite:///./secure_proto.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
