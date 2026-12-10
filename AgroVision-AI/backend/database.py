from contextlib import contextmanager
from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Float, JSON, text, ForeignKey, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from .config import settings


class Base(DeclarativeBase):
    pass


class Visitor(Base):
    __tablename__ = 'visitors'
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    expires_at: Mapped[float] = mapped_column(Float)


class Record(Base):
    __tablename__ = 'detections'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner: Mapped[str] = mapped_column(String(64), ForeignKey('visitors.token_hash', ondelete='CASCADE'), index=True)
    created_at: Mapped[str] = mapped_column(String(40), index=True)
    result: Mapped[dict] = mapped_column(JSON)
    advisories: Mapped[list] = mapped_column(JSON, default=list)


engine = create_engine(settings.database_url, pool_pre_ping=True,
                       connect_args={'check_same_thread': False} if settings.database_url.startswith('sqlite') else {})

if engine.dialect.name == 'sqlite':
    @event.listens_for(engine, 'connect')
    def enable_foreign_keys(connection, _):
        connection.execute('PRAGMA foreign_keys=ON')


def initialize():
    # Hosted PostgreSQL is provisioned explicitly with database/schema.sql.
    if engine.dialect.name == 'sqlite':
        Base.metadata.create_all(engine)


@contextmanager
def transaction(owner=None):
    with Session(engine) as db:
        try:
            if owner and engine.dialect.name == 'postgresql':
                db.execute(text("SELECT set_config('app.owner', :owner, true)"), {'owner': owner})
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise


def serialize(record):
    return {**record.result, 'id': record.id, 'created_at': record.created_at,
            'advisories': record.advisories}


def utcnow():
    return datetime.now(timezone.utc).isoformat()
