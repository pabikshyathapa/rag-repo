
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String

from app.databases.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    email = Column(String, nullable=False)

    interview_date = Column(String, nullable=False)

    interview_time = Column(String, nullable=False)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
