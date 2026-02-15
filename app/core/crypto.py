import base64
import json
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.config import settings


class AESCipher:
    def __init__(self, key: str):
        key_bytes = base64.urlsafe_b64decode(key.encode())
        if len(key_bytes) not in (16, 24, 32):
            raise ValueError("ENCRYPTION_KEY must decode to 16, 24, or 32 bytes")
        self.key = key_bytes

    def encrypt(self, value: str) -> str:
        nonce = os.urandom(12)
        aesgcm = AESGCM(self.key)
        ciphertext = aesgcm.encrypt(nonce, value.encode(), None)
        payload = {"nonce": base64.b64encode(nonce).decode(), "ciphertext": base64.b64encode(ciphertext).decode()}
        return base64.b64encode(json.dumps(payload).encode()).decode()

    def decrypt(self, encrypted_value: str) -> str:
        payload = json.loads(base64.b64decode(encrypted_value.encode()).decode())
        nonce = base64.b64decode(payload["nonce"])
        ciphertext = base64.b64decode(payload["ciphertext"])
        aesgcm = AESGCM(self.key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode()


cipher = AESCipher(settings.encryption_key)
