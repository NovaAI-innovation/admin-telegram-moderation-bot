from sqlalchemy.orm import Session
from db.models.group_config import GroupConfig

class GroupConfigRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_config(self, chat_id: int) -> GroupConfig:
        config = self.db.query(GroupConfig).filter(GroupConfig.chat_id == chat_id).first()
        if not config:
            # Create default config if not exists
            config = GroupConfig(chat_id=chat_id)
            self.db.add(config)
            self.db.commit()
            self.db.refresh(config)
        return config

    def update_config(self, chat_id: int, **kwargs):
        config = self.get_config(chat_id)
        for key, value in kwargs.items():
            if hasattr(config, key):
                setattr(config, key, value)
        self.db.commit()
        self.db.refresh(config)
        return config
