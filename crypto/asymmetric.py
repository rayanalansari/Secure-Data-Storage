from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend
import os


def generate_rsa_keys(user_id: str):
    """
    Generates an RSA key pair for a user.
    Keys are stored on disk for reuse.
    """

    os.makedirs("keys", exist_ok=True)

    private_key_path = f"keys/{user_id}_private.pem"
    public_key_path = f"keys/{user_id}_public.pem"

    if os.path.exists(private_key_path):
        return  # Keys already exist

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    public_key = private_key.public_key()

    with open(private_key_path, "wb") as f:
        f.write(
            private_key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption()
            )
        )

    with open(public_key_path, "wb") as f:
        f.write(
            public_key.public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )


def sign_data(data: bytes, user_id: str) -> bytes:
    """
    Signs data using the user's private RSA key.
    """

    with open(f"keys/{user_id}_private.pem", "rb") as f:
        private_key = serialization.load_pem_private_key(
            f.read(), password=None, backend=default_backend()
        )

    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    return signature


def verify_signature(data: bytes, signature: bytes, user_id: str) -> bool:
    """
    Verifies the digital signature using the user's public key.
    """

    with open(f"keys/{user_id}_public.pem", "rb") as f:
        public_key = serialization.load_pem_public_key(
            f.read(), backend=default_backend()
        )

    try:
        public_key.verify(
            signature,
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False
