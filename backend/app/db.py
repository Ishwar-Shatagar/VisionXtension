from sqlalchemy import create_engine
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
        try:
            with engine.begin() as conn:
                existing_cols = conn.execute(
                    "PRAGMA table_info(live_browser_state)"
                ).fetchall()
                existing_names = {col[1] for col in existing_cols}

                if "open_tabs_detail_json" not in existing_names:
                    conn.execute(
                        "ALTER TABLE live_browser_state ADD COLUMN open_tabs_detail_json TEXT DEFAULT '[]'"
                    )
                if "currently_open_domains" not in existing_names:
                    conn.execute(
                        "ALTER TABLE live_browser_state ADD COLUMN currently_open_domains TEXT DEFAULT '[]'"
                    )
        except Exception:
            pass
