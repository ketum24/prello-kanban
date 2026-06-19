
from pwdlib import PasswordHash
import os
from dotenv import load_dotenv
from pathlib import Path

password_hash = PasswordHash.recommended()


env_path = Path('..') / Path('..') / '.env'

load_dotenv(dotenv_path=env_path)
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')


def pw_hasher(password):
    return password_hash.hash(password)