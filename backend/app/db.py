from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.app.config import settings

# For SQLite, enable check_same_thread=False
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency yielding database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create database tables if they do not exist and migrate legacy SQLite schemas."""
    Base.metadata.create_all(bind=engine)

    if settings.DATABASE_URL.startswith("sqlite"):
        # Use SQLAlchemy inspector (compatible with v2.x) to read existing columns
        insp = inspect(engine)
        try:
            existing_cols = {col["name"] for col in insp.get_columns("live_browser_state")}
        except Exception:
            existing_cols = set()

        migrations = []
        if "open_tabs_detail_json" not in existing_cols:
            migrations.append(
                text("ALTER TABLE live_browser_state ADD COLUMN open_tabs_detail_json TEXT DEFAULT '[]'")
            )
        if "currently_open_domains" not in existing_cols:
            migrations.append(
                text("ALTER TABLE live_browser_state ADD COLUMN currently_open_domains TEXT DEFAULT '[]'")
            )

        for stmt in migrations:
            try:
                with engine.begin() as conn:
                    conn.execute(stmt)
            except Exception:
                pass
