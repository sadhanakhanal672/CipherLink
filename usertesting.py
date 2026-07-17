import time
from faker import Faker
from sqlalchemy import text
from app import create_app, db, bcrypt
from app.models import User

fake = Faker()
app = create_app()

# ─── 1) Speed up password hashing ──────────────────────────────────────────────────
def fast_set_password(self, password):
    # lower bcrypt rounds from default (12+) to 4 for test speed
    self.password_hash = bcrypt.generate_password_hash(
        password, rounds=4
    ).decode('utf-8')

User.set_password = fast_set_password


# ─── 2) Bulk‐create users with SQLite optimizations ───────────────────────────────
def create_users(total=5000, batch_size=1000):
    with app.app_context():
        # Tune SQLite for bulk inserts
        db.session.execute(text("PRAGMA synchronous = OFF"))
        db.session.execute(text("PRAGMA journal_mode = MEMORY"))
        db.session.commit()

        print(f"\n🚀 Starting creation of {total} users...\n")
        start = time.time()

        sess = db.session
        sess.autoflush = False  # avoid per-add flush
        buffer = []
        created = 0

        for i in range(total):
            email = f"user{i}@test.com"
            # skip if already exists (idempotent)
            if User.query.filter_by(email=email).first():
                continue

            user = User(
                username=f"{fake.user_name()}{i}",
                email=email
            )
            user.set_password("Test@1234")
            buffer.append(user)
            created += 1

            if len(buffer) >= batch_size:
                sess.bulk_save_objects(buffer)
                sess.commit()
                elapsed = time.time() - start
                print(f"✅ {created} users committed | Elapsed: {elapsed:.2f}s")
                buffer.clear()

        # final commit for any leftover users
        if buffer:
            sess.bulk_save_objects(buffer)
            sess.commit()

        total_time = time.time() - start
        avg = total_time / created if created else 0

        print(f"\n🎉 Finished creating {created} users.")
        print(f"🕒 Total time taken: {total_time:.2f} seconds")
        print(f"⚙️ Average time per user: {avg:.4f} seconds\n")


if __name__ == "__main__":
    create_users(5000, batch_size=1000)
