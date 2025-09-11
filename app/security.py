# app/security.py
import os, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.keywrap import aes_key_wrap, aes_key_unwrap

# KEK: Key Encryption Key (256-bit) - store securely (env or OS keyring)
# For prototype, set in env: export KEK_BASE64=$(python -c "import os,base64; print(base64.b64encode(os.urandom(32)).decode())")
KEK_B64 = os.environ.get("KEK_B64")
if not KEK_B64:
    raise RuntimeError("Set KEK_B64 env var (base64 32 bytes)")
KEK = base64.b64decode(KEK_B64)  # must be 32 bytes for AES-256 key wrap

def generate_dek():
    return AESGCM.generate_key(bit_length=256)  # 32 bytes

def wrap_dek(dek: bytes) -> str:
    # AES Key Wrap (RFC3394)
    wrapped = aes_key_wrap(KEK, dek)
    return base64.b64encode(wrapped).decode()

def unwrap_dek(wrapped_b64: str) -> bytes:
    wrapped = base64.b64decode(wrapped_b64)
    dek = aes_key_unwrap(KEK, wrapped)
    return dek

def encrypt_file_bytes(plaintext: bytes):
    dek = generate_dek()
    aesgcm = AESGCM(dek)
    nonce = os.urandom(12)
    ct = aesgcm.encrypt(nonce, plaintext, None)  # contains tag
    wrapped = wrap_dek(dek)
    return {
        "ciphertext": base64.b64encode(ct).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "wrapped_dek": wrapped
    }

def decrypt_file_bytes(ciphertext_b64: str, nonce_b64: str, wrapped_dek_b64: str) -> bytes:
    dek = unwrap_dek(wrapped_dek_b64)
    aesgcm = AESGCM(dek)
    ct = base64.b64decode(ciphertext_b64)
    nonce = base64.b64decode(nonce_b64)
    pt = aesgcm.decrypt(nonce, ct, None)
    return pt
