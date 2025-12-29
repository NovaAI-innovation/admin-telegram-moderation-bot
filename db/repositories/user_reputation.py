from sqlalchemy.orm import Session
from db.models.user_reputation import UserReputation

class UserReputationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_reputation(self, user_id: int) -> UserReputation:
        rep = self.db.query(UserReputation).filter(UserReputation.user_id == user_id).first()
        if not rep:
            rep = UserReputation(user_id=user_id)
            self.db.add(rep)
            self.db.commit()
            self.db.refresh(rep)
        return rep

    def warn_user(self, user_id: int) -> int:
        rep = self.get_reputation(user_id)
        rep.warnings_count += 1
        self.db.commit()
        return rep.warnings_count

    def update_risk_score(self, user_id: int, score_delta: float):
        rep = self.get_reputation(user_id)
        rep.risk_score += score_delta
        self.db.commit()
        return rep.risk_score
