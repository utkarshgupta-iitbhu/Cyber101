"""Simple password-based encryption for the stego vault."""
import base64
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


SALT_SIZE = 16
PBKDF2_ITERATIONS = 120_000

class CryptoEngine:
    def _derive_key(self, password: str, salt: bytes) -> bytes:
        if not password:
            raise ValueError("Password cannot be empty.")
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=PBKDF2_ITERATIONS,
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))

    def encrypted_size(self, data_size: int) -> int:
        """Return the exact stored size for a plaintext payload."""
        if data_size < 0:
            raise ValueError("Data size cannot be negative.")
        padded_size = ((data_size // 16) + 1) * 16
        token_size = 57 + padded_size
        encoded_token_size = ((token_size + 2) // 3) * 4
        return SALT_SIZE + encoded_token_size

    def encrypt_data(self, data: bytes, password: str) -> bytes:
        if not data or not password:
            raise ValueError("Data payload and password cannot be empty.")
        
        salt = Fernet.generate_key()[:SALT_SIZE]
        return salt + Fernet(self._derive_key(password, salt)).encrypt(data)

    def decrypt_data(self, payload: bytes, password: str) -> bytes:
        if len(payload) <= SALT_SIZE:
            raise ValueError("Decryption failed: Invalid vault payload.")
        salt, token = payload[:SALT_SIZE], payload[SALT_SIZE:]
        f = Fernet(self._derive_key(password, salt))
        try:
            return f.decrypt(token)
        except InvalidToken:
            raise ValueError("Decryption failed: Incorrect password or corrupted data.")