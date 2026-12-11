from pwdlib import PasswordHash
import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timezone, timedelta
import jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import secrets

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

password_hash = PasswordHash.recommended()


env_path = Path(__file__).resolve().parent.parent.parent / '.env'

load_dotenv(dotenv_path=env_path)
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')
PUBLIC_WEB_URL = os.getenv('PRELLO_PUBLIC_WEB_URL', 'http://localhost:5173').rstrip('/')


def pw_hasher(password):
    return password_hash.hash(password)


def create_token(payload_data: dict):
    expire = datetime.now(timezone.utc) + timedelta(minutes=15)

    to_encode = payload_data.copy()
    to_encode.update({'exp': expire, 'iat': datetime.now(timezone.utc)})

    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM) 
    return token


def generate_url_code():
    url_code = secrets.token_urlsafe(16)
    return url_code

