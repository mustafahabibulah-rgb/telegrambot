from sqlalchemy import BigInteger, Column, String
from database.base import Base
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.base import Base
from sqlalchemy.orm import declarative_base

Base = declarative_base()





DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database.db")

engine = create_engine(DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine)


def init_database():
    import database.models
    Base.metadata.create_all(bind=engine)





class UserBase(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, index=True)
    name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    language = Column(String(10), nullable=True)





















    def update_user_language(telegram_id: int, language_code: str):
        """Обновляет или устанавливает язык пользователя."""
        with Session() as session:
            user = session.query(UserBase).filter_by(id=telegram_id).first()
            if user:
                user.language = language_code
                session.commit()
                return True
            return False