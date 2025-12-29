from sqlalchemy import Column, Integer, BigInteger, String, JSON, Boolean
from db.base import Base

class GroupConfig(Base):
    __tablename__ = "group_configs"

    chat_id = Column(BigInteger, primary_key=True, index=True)
    link_filter_enabled = Column(Boolean, default=True)
    spam_filter_enabled = Column(Boolean, default=True)
    captcha_enabled = Column(Boolean, default=True)
    raid_mode_enabled = Column(Boolean, default=True)
    raid_threshold = Column(Integer, default=10)
    probation_minutes = Column(Integer, default=5)
    
    # Store custom regex or blacklists as JSON
    custom_rules = Column(JSON, default=dict)
