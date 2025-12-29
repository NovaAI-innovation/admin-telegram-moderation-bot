from sqlalchemy import Column, Integer, String, DateTime, BigInteger
from sqlalchemy.sql import func
from db.base import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(BigInteger, index=True)
    chat_id = Column(BigInteger)
    rule_triggered = Column(String)
    action_taken = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # We do NOT store message content as per privacy requirements
