import os
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.backends import default_backend


def derive_key(password: str, user_id: str) -> bytes:
    """
    Derives a unique symmetric key for each user based on:
    - User password
    - User identity (user_id)
    """

    # Combine password and user identity
    combined_secret = (password + user_id).encode()

    # Each user gets a persistent salt
    salt_file = f"keys/{user_id}_salt.bin"
    os.makedirs("keys", exist_ok=True)

    if os.path.exists(salt_file):
        with open(salt_file, "rb") as f:
            salt = f.read()
    else:
        salt = os.urandom(16)
        with open(salt_file, "wb") as f:
            f.write(salt)

    kdf = Scrypt(
        salt=salt,
        length=32,  # 256-bit key (AES-256)
        n=2**14,
        r=8,
        p=1,
        backend=default_backend()
    )

    return kdf.derive(combined_secret)
