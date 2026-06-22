from pwdlib import PasswordHash
import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timezone, timedelta
import jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

password_hash = PasswordHash.recommended()


env_path = Path(__file__).resolve().parent.parent.parent / '.env'

load_dotenv(dotenv_path=env_path)
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')


def pw_hasher(password):
    return password_hash.hash(password)


def create_token(payload_data: dict):
    expire = datetime.now(timezone.utc) + timedelta(minutes=15)

    to_encode = payload_data.copy()
    to_encode.update({'exp': expire, 'iat': datetime.now(timezone.utc)})

    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM) 
    return token