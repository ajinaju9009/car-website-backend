from datetime import datetime, timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from jose import jwt


# =========================================================
# ARGON2
# =========================================================

password_hasher = PasswordHasher()


# =========================================================
# JWT
# =========================================================

SECRET_KEY = "A1_MOTORS_CHANGE_THIS_SECRET_KEY_2026"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60


# =========================================================
# HASH PASSWORD
# =========================================================

def hash_password(password: str):

    return password_hasher.hash(password)


# =========================================================
# VERIFY PASSWORD
# =========================================================

def verify_password(
    plain_password: str,
    hashed_password: str
):

    try:

        password_hasher.verify(
            hashed_password,
            plain_password
        )

        return True

    except VerifyMismatchError:

        return False


# =========================================================
# CREATE JWT TOKEN
# =========================================================

def create_access_token(
    user_id: int,
    email: str
):

    expire = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "email": email,
        "exp": expire
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token