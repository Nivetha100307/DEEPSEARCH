**Secure File Management System**

A FastAPI-based secure file management system with role-based access control, encrypted file storage, and audit logging.
Designed for handling sensitive files (e.g., HR, Finance) with strong cryptography and multi-factor authentication support.

**Features**

1. User Authentication & Authorization
     Passwords hashed with bcrypt.
     JWT-based session tokens.
     Optional TOTP (2FA) support via pyotp.
2. File Security
     Files encrypted with AES-GCM.
     Per-file Data Encryption Key (DEK) wrapped using a master Key Encryption Key (KEK).
     Encrypted files stored on disk; metadata stored in SQLite.
3. Access Control
     Role-based restrictions (HR, Finance, Admin, etc.).
     Only authorized roles (or Admin) can download files.
4. Audit Logging
     All upload/download attempts are logged with results.
     Tracks user, action, timestamp, and status.
5. REST API Endpoints
     /signup/ → Register a user.
     /token → Login & receive JWT.
     /upload/ → Upload and encrypt a file.
     /download/{file_id} → Secure file retrieval.
     / → Health check.

**Project Structure**
app/
├── main.py        # FastAPI app with routes (auth, upload, download)
├── auth.py        # User authentication, JWT, TOTP
├── security.py    # AES-GCM encryption, KEK/DEK wrapping
├── models.py      # SQLAlchemy ORM models (User, FileMeta, AuditLog)
├── audit.py       # Event logging to DB

**Setup & Installation**
1. Clone the app
       git clone https://github.com/yourusername/secure-file-system.git
       cd secure-file-system
2. Create a virtual environment
       python -m venv venv
       source venv/bin/activate   # Linux/Mac
       venv\Scripts\activate      # Windows
3. Install dependencies
       pip install -r requirements.txt
4. Set environment variables
       export KEK_B64=$(python -c "import os,base64; print(base64.b64encode(os.urandom(32)).decode())")
       export JWT_SECRET="your-secret-key"

5. Run the server
       uvicorn app.main:app --reload
6. Visit API docs at 👉 http://127.0.0.1:8000/docs
