from sqlalchemy import Column, Integer, BigInteger, Float
from db.base import Base

class UserReputation(Base):
    __tablename__ = "user_reputations"

    user_id = Column(BigInteger, primary_key=True, index=True)
    warnings_count = Column(Integer, default=0)
    risk_score = Column(Float, default=0.0)
    
    # Track metadata like total messages (optional for Phase 4)
    total_messages = Column(Integer, default=0)
