"""
Database setup for the Digital Payment Ecosystem Security Assessment platform.
Uses SQLite for simple local deployment, as specified in the project methodology.
"""
import json
import os
from sqlalchemy import create_engine, Column, String, Integer, Float, Text
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "assessment.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def json_list(value):
    """Helper: store python list as JSON text."""
    return json.dumps(value or [])


class PaymentEntity(Base):
    __tablename__ = "entities"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    layer = Column(String, nullable=False)
    description = Column(Text)
    website = Column(String)
    payment_type = Column(String)
    role = Column(Text)
    technologies = Column(Text)          # JSON list
    apis = Column(Text)                  # JSON list
    auth_mechanisms = Column(Text)       # JSON list
    regulations = Column(Text)           # JSON list
    security_considerations = Column(Text)
    sources = Column(Text)               # JSON list of source ids


class Risk(Base):
    __tablename__ = "risks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(String, nullable=False)
    entity_type = Column(String)         # denormalized: entity.category
    layer = Column(String, nullable=False)
    component = Column(String)
    stride_category = Column(String, nullable=False)
    threat = Column(String, nullable=False)
    asset = Column(String)
    description = Column(Text)
    damage = Column(Integer, nullable=False)
    reproducibility = Column(Integer, nullable=False)
    exploitability = Column(Integer, nullable=False)
    affected_users = Column(Integer, nullable=False)
    discoverability = Column(Integer, nullable=False)
    dread_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)
    impact = Column(Text)
    existing_controls = Column(Text)
    recommended_controls = Column(Text)
    framework_mapping = Column(Text)     # JSON list
    source = Column(String)
    confidence = Column(String, nullable=False, default="Medium")


class Source(Base):
    __tablename__ = "sources"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    organization = Column(String)
    url = Column(String)
    date = Column(String)
    entity = Column(String)
    relevant_finding = Column(Text)
    source_type = Column(String)


def init_db():
    Base.metadata.create_all(engine)


def get_session():
    return SessionLocal()
