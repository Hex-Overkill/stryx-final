from app import db
from sqlalchemy import text

# Connect to the database
with db.engine.connect() as conn:
    # Add the username column
    conn.execute(text("ALTER TABLE user ADD COLUMN username TEXT;"))

    # Optional: populate username for existing users (use email prefix)
    conn.execute(text("""
        UPDATE user
        SET username = substr(email, 1, instr(email,'@')-1)
        WHERE username IS NULL;
    """))

    conn.commit()

print("Username column added successfully!")
