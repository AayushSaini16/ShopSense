from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from app.core.config import get_settings


settings = get_settings()


DATABASE_URL = URL.create(

    drivername="postgresql+psycopg",

    username=settings.DB_USER,

    password=settings.DB_PASSWORD.get_secret_value(),

    host=settings.DB_HOST,

    port=settings.DB_PORT,

    database=settings.DB_NAME,

)


engine = create_engine(

    DATABASE_URL,

    pool_pre_ping=True,

    pool_size=5,

    max_overflow=10,

    echo=False,

)