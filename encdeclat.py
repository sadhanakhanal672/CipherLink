# encryption_test.py

import time

from app import create_app, db
from app.auth.utils import (decrypt_message, encrypt_message, sign_data,
                            verify_signature)
from app.models import User

app = create_app()


def run_benchmark():
    with app.app_context():
        user = User.query.filter_by(email="user1@test.com").first()

        if not user:
            print("User not found.")
            return

        public_key = user.get_public_key()
        private_key = user.get_private_key()

        messages = {
            "Small": "A" * 512,             # <1KB
            "Medium": "B" * 10_000,         # 10KB
            "Large": "C" * 1_000_000        # ~1MB
        }

        print("\n🔐 Encryption / Decryption Benchmark\n")
        for label, msg in messages.items():
            start = time.time()
            encrypted = encrypt_message(msg, public_key)
            enc_time = time.time() - start

            start = time.time()
            decrypted = decrypt_message(encrypted, private_key)
            dec_time = time.time() - start

            print(
                f"{label:<6} → Encrypt: {enc_time:.4f}s | Decrypt: {dec_time:.4f}s | Match: {decrypted == msg}")

        print("\n📦 End-to-End Delivery Test\n")
        test_msg = "Test message for delivery benchmark." * 100

        start = time.time()
        encrypted = encrypt_message(test_msg, public_key)
        signature = sign_data(test_msg, private_key)
        time.sleep(0.005)  # simulate network latency
        decrypted = decrypt_message(encrypted, private_key)
        verified = verify_signature(decrypted, signature, public_key)
        total_time = time.time() - start

        print(
            f"End-to-End → Total Time: {total_time:.4f}s | Signature Valid: {verified}")


if __name__ == "__main__":
    run_benchmark()
