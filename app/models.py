import datetime

from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="operator")  # operator | admin
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    checks = relationship("CheckRun", back_populates="user")


class CheckRun(Base):
    """One audit record per B/L check performed. Stores the extracted
    field data and the full comparison result for traceability."""

    __tablename__ = "check_runs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    verdict = Column(String, nullable=False)  # "ok" | "hold"
    error_count = Column(Integer, default=0)
    warning_count = Column(Integer, default=0)

    draft_bl_number = Column(String, nullable=True)

    # Raw extracted JSON per document (stored as text for portability)
    draft_extracted = Column(Text, nullable=True)
    invoice_extracted = Column(Text, nullable=True)
    containers_extracted = Column(Text, nullable=True)
    previous_extracted = Column(Text, nullable=True)

    # Full structured comparison result (categories, rows, statuses)
    result_json = Column(Text, nullable=False)

    user = relationship("User", back_populates="checks")
