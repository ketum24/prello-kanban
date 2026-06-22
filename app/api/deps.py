from app import models
from app.core import db, security
from sqlalchemy import select
from app.schemas import user




def verify_pw(password, hashed_password):
    return security.password_hash.verify(password, hashed_password)

