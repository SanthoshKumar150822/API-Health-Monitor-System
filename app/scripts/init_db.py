"""
Initialize database with sample data for testing
"""
from app.database.session import SessionLocal
from app.models.monitor import Monitor
from app.database.base import Base
from app.database.session import engine
import uuid

def init_db():
    """Create tables and add sample monitors"""
    
    # Create all tables
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing = db.query(Monitor).first()
        if existing:
            print("⚠️  Database already has data. Skipping initialization.")
            return
        
        # Sample monitors
        monitors = [
            Monitor(
                id=str(uuid.uuid4()),
                name="Google Health Check",
                endpoint_url="https://www.google.com",
                http_method="GET",
                check_interval=60,
                timeout=10,
                expected_status_code=200,
                user_email="admin@example.com",
                is_active=True
            ),
            Monitor(
                id=str(uuid.uuid4()),
                name="GitHub API",
                endpoint_url="https://api.github.com",
                http_method="GET",
                check_interval=120,
                timeout=15,
                expected_status_code=200,
                user_email="admin@example.com",
                is_active=True
            ),
            Monitor(
                id=str(uuid.uuid4()),
                name="JSONPlaceholder API",
                endpoint_url="https://jsonplaceholder.typicode.com/posts/1",
                http_method="GET",
                check_interval=90,
                timeout=10,
                expected_status_code=200,
                user_email="admin@example.com",
                is_active=True
            )
        ]
        
        db.add_all(monitors)
        db.commit()
        
        print(f"✅ Added {len(monitors)} sample monitors")
        print("\nSample monitors:")
        for m in monitors:
            print(f"  - {m.name}: {m.endpoint_url}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()