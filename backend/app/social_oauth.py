"""Signed OAuth state and encrypted SQLite token storage."""
import base64, hashlib, hmac, json, os, secrets, sqlite3, time
from pathlib import Path
from cryptography.fernet import Fernet

def _connect():
    path=Path(os.getenv("SOCIAL_TOKEN_DB_PATH","/var/data/social_tokens.db"))
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS oauth_states (nonce TEXT PRIMARY KEY, provider TEXT NOT NULL, expires_at INTEGER NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS social_tokens (provider TEXT PRIMARY KEY, encrypted_payload BLOB NOT NULL, updated_at INTEGER NOT NULL)")
    db.commit()
    return db

def _secret():
    value=os.getenv("SOCIAL_OAUTH_STATE_SECRET","")
    if len(value)<32: raise RuntimeError("SOCIAL_OAUTH_STATE_SECRET must contain at least 32 characters.")
    return value.encode()

def _fernet():
    key=os.getenv("SOCIAL_TOKEN_ENCRYPTION_KEY","")
    if not key: raise RuntimeError("SOCIAL_TOKEN_ENCRYPTION_KEY is not configured.")
    try: return Fernet(key.encode())
    except Exception as exc: raise RuntimeError("SOCIAL_TOKEN_ENCRYPTION_KEY must be a valid Fernet key.") from exc

def create_state(provider):
    nonce=secrets.token_urlsafe(24); expires=int(time.time())+600
    payload=json.dumps({"provider":provider,"nonce":nonce,"exp":expires},separators=(",",":")).encode()
    encoded=base64.urlsafe_b64encode(payload).decode().rstrip("=")
    signature=hmac.new(_secret(),encoded.encode(),hashlib.sha256).hexdigest()
    with _connect() as db: db.execute("INSERT INTO oauth_states VALUES (?,?,?)",(nonce,provider,expires))
    return encoded+"."+signature

def consume_state(state,provider):
    try:
        encoded,signature=state.split(".",1)
        expected=hmac.new(_secret(),encoded.encode(),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature,expected): return False
        payload=json.loads(base64.urlsafe_b64decode(encoded+"="*(-len(encoded)%4)))
        if payload.get("provider")!=provider or int(payload.get("exp",0))<int(time.time()): return False
        with _connect() as db:
            cur=db.execute("DELETE FROM oauth_states WHERE nonce=? AND provider=? AND expires_at>=?",(payload["nonce"],provider,int(time.time())))
            return cur.rowcount==1
    except (ValueError,KeyError,TypeError,json.JSONDecodeError): return False

def save_tokens(provider,payload):
    encrypted=_fernet().encrypt(json.dumps(payload).encode())
    with _connect() as db:
        db.execute("INSERT INTO social_tokens VALUES (?,?,?) ON CONFLICT(provider) DO UPDATE SET encrypted_payload=excluded.encrypted_payload,updated_at=excluded.updated_at",(provider,encrypted,int(time.time())))

def connected_providers():
    with _connect() as db: rows=db.execute("SELECT provider FROM social_tokens").fetchall()
    return [row[0] for row in rows]

def delete_tokens(provider):
    with _connect() as db: db.execute("DELETE FROM social_tokens WHERE provider=?",(provider,))
