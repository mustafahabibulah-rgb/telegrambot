from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base

engine = create_engine("sqlite:///db/database.db")

Session = sessionmaker(bind=engine)

def init_database():
    Base.metadata.create_all(bind=engine)


