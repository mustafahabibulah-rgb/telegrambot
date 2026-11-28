from sqlalchemy import BigInteger, Column, String
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from sqlalchemy.orm import declarative_base

Base = declarative_base()








class UserBase(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True)
    name = Column(String)
    language = Column(String, default="ru")
    phone = Column(String, nullable=True)
    group_id = Column(BigInteger, nullable=True)  # <-- добавь только эту строку в свой старый класс

    # ... здесь остаются твои старые методы (на 55-90 строках)







DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database.db")

engine = create_engine(DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine)


def init_database():
    import database.models
    Base.metadata.create_all(bind=engine)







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