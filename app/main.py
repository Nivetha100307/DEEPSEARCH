# app/main.py
import os, shutil
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Header
from fastapi.security import OAuth2PasswordRequestForm
from app.models import init_db, SessionLocal, FileMeta
from app.security import encrypt_file_bytes, decrypt_file_bytes
from app.auth import authenticate_user, verify_token, create_user
from app.audit import log_event
from sqlalchemy.exc import NoResultFound
import base64, PyPDF2

DATA_DIR = "./data"
os.makedirs(DATA_DIR, exist_ok=True)
init_db()
app = FastAPI()

# --- Auth endpoints (simple) ---
@app.post("/signup/")
def signup(username: str, password: str, role: str, totp_secret: str = None):
    create_user(username, password, role, totp_secret)
    return {"status":"created"}

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # form fields: username, password; optionally include totp via header X-TOTP
    totp = None
    # (client can pass totp via header; in real client, include field)
    # We allow totp code in password with separator e.g., passwd||123456 - but simpler: use header
    return authenticate_user(form_data.username, form_data.password, totp)

# --- Upload endpoint ---
@app.post("/upload/")
async def upload(file: UploadFile = File(...), allowed_roles: str = "HR", authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(401, "Missing token")
    token = authorization.split("Bearer ")[-1]
    claims = verify_token(token)
    uploader = claims.get("sub")
    # read file bytes
    content = await file.read()
    # optional: extract text for search (very small demo)
    text = ""
    if file.filename.lower().endswith(".pdf"):
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(content))
            text = "\n".join(p.extract_text() or "" for p in reader.pages)
        except Exception:
            text = ""
    # encrypt bytes
    enc = encrypt_file_bytes(content)
    # store ciphertext as a file
    storage_path = os.path.join(DATA_DIR, f"{file.filename}.enc")
    with open(storage_path, "wb") as f:
        f.write(base64.b64decode(enc["ciphertext"]))
    # persist metadata
    db = SessionLocal()
    fm = FileMeta(filename=file.filename, storage_path=storage_path,
                  wrapped_dek=enc["wrapped_dek"], nonce=enc["nonce"],
                  allowed_roles=allowed_roles, uploaded_by=uploader)
    db.add(fm)
    db.commit()
    file_id = fm.id
    db.close()
    log_event(uploader, "upload", file_id, "OK", f"allowed_roles={allowed_roles}")
    return {"status":"uploaded","file_id":file_id}

# --- Access endpoint ---
@app.get("/download/{file_id}")
def download(file_id: int, authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(401, "Missing token")
    token = authorization.split("Bearer ")[-1]
    claims = verify_token(token)
    username = claims.get("sub")
    role = claims.get("role")
    db = SessionLocal()
    filemeta = db.query(FileMeta).filter(FileMeta.id == file_id).first()
    if not filemeta:
        raise HTTPException(404, "File not found")
    allowed_roles = [r.strip() for r in filemeta.allowed_roles.split(",")]
    if role not in allowed_roles and role != "Admin":
        log_event(username, "download", file_id, "DENIED", f"role={role}")
        raise HTTPException(403, "Access denied")
    # read ciphertext
    with open(filemeta.storage_path, "rb") as f:
        ct = base64.b64encode(f.read()).decode()
    try:
        pt = decrypt_file_bytes(ct, filemeta.nonce, filemeta.wrapped_dek)
    except Exception as e:
        log_event(username, "download", file_id, "ERROR", str(e))
        raise HTTPException(500, "Decryption failed")
    # write a temp file to disk to return path (or return bytes directly)
    tmp_path = os.path.join(DATA_DIR, f"tmp_{filemeta.filename}")
    with open(tmp_path, "wb") as f:
        f.write(pt)
    log_event(username, "download", file_id, "OK")
    return {"status":"ready","path":tmp_path}
@app.get("/")
def read_root():
    return {"message": "🚀 Secure App Running Successfully"}
