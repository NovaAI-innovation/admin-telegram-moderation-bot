from sqlalchemy.orm import Session
from db.models.audit_log import AuditLog

class AuditLogRepository:
    def __init__(self, db: Session):
        self.db = db

    def log_action(self, user_id: int, chat_id: int, rule: str, action: str):
        db_item = AuditLog(
            user_id=user_id,
            chat_id=chat_id,
            rule_triggered=rule,
            action_taken=action
        )
        self.db.add(db_item)
        self.db.commit()
        self.db.refresh(db_item)
        return db_item
