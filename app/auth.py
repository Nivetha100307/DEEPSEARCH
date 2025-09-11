# app/auth.py
import os, datetime, jwt, pyotp
from passlib.hash import bcrypt
from fastapi import HTTPException
from app.models import SessionLocal, User

JWT_SECRET = os.environ.get("JWT_SECRET", "dev-jwt-secret")  # replace in prod
JWT_ALG = "HS256"
ACCESS_EXPIRE_MINUTES = 60

def create_user(username, password, role, totp_secret=None):
    db = SessionLocal()
    h = bcrypt.hash(password)
    user = User(username=username, password_hash=h, role=role, totp_secret=totp_secret)
    db.add(user)
    db.commit()
    db.close()

def verify_password(password, hashed):
    return bcrypt.verify(password, hashed)

def create_access_token(username, role):
    now = datetime.datetime.utcnow()
    payload = {
        "sub": username,
        "role": role,
        "iat": now.timestamp(),
        "exp": (now + datetime.timedelta(minutes=ACCESS_EXPIRE_MINUTES)).timestamp()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

def verify_token(token):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

def authenticate_user(username, password, totp_code=None):
    db = SessionLocal()
    user = db.query(User).filter_by(username=username).first()
    db.close()
    if not user: 
        raise HTTPException(401, "Invalid credentials")
    if not verify_password(password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    # if totp required
    if user.totp_secret:
        if not totp_code:
            raise HTTPException(400, "TOTP required")
        if not pyotp.TOTP(user.totp_secret).verify(totp_code):
            raise HTTPException(401, "Invalid TOTP")
    token = create_access_token(user.username, user.role)
    return {"access_token": token, "token_type": "bearer"}
