from sqlalchemy import Column, Integer, String, Float, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
import redis

Base = declarative_base()

class Restaurant(Base):
    __tablename__ = 'restaurants'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    cuisine = Column(String)
    rating = Column(Float)
    location = Column(String)

    def __repr__(self):
        return f"<Restaurant(name={self.name}, cuisine={self.cuisine}, rating={self.rating}, location={self.location})>"

# Database setup
DATABASE_URL = "sqlite:///./test.db"  # Change to your database URL
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Redis setup
REDIS_URL = "redis://localhost:6379/0"  # Change to your Redis URL
redis_client = redis.StrictRedis.from_url(REDIS_URL)

def init_cache():
    FastAPICache.init(RedisBackend(redis_client), prefix="fastapi-cache")

# Create the database tables
def init_db():
    Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()