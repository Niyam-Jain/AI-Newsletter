"""Migration script to add name column to users table."""
from app.core.database import engine
from sqlalchemy import text

def migrate():
    """Add name column to users table."""
    with engine.connect() as conn:
        try:
            # Try to add the column
            conn.execute(text("ALTER TABLE users ADD COLUMN name VARCHAR(255)"))
            conn.commit()
            print("✓ Successfully added 'name' column to users table")
        except Exception as e:
            if "duplicate column" in str(e).lower() or "already exists" in str(e).lower():
                print("✓ Column 'name' already exists in users table")
            else:
                print(f"✗ Error: {e}")
                raise

if __name__ == "__main__":
    migrate()
