from sqlalchemy.orm import Session
from datetime import date

from app.models.usage import Usage

class CRUDUsage:
    def get_or_create(self, db: Session, *, user_id: str, period: date) -> Usage:
        """
        Gets the usage record for a user for a given period, creating it if it doesn't exist.
        """
        usage = db.query(Usage).filter(Usage.user_id == user_id, Usage.period == period).first()
        if not usage:
            usage = Usage(user_id=user_id, period=period, minutes_used=0, docs_used=0)
            db.add(usage)
            db.commit()
            db.refresh(usage)
        return usage

    def increment_usage(self, db: Session, *, user_id: str, period: date, docs: int = 0, minutes: int = 0):
        """
        Increments the usage for a user.
        """
        usage = self.get_or_create(db, user_id=user_id, period=period)
        usage.docs_used += docs
        usage.minutes_used += minutes
        db.add(usage)
        db.commit()
        db.refresh(usage)
        return usage

usage = CRUDUsage()
