

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-5514685f7f414e6aa99170ef8d0f39b3-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzI3Njk4NTEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWNjMTUxLTFjMDEtN2ViNS1hMTNkLWFjMTNhY2U5MDhiYiJdfSwicnciOnsibnMiOlsiMDE5Y2MxNTEtMWMwMS03ZWI1LWExM2QtYWMxM2FjZTkwOGJiIl19fSwicmlkIjoiNzg0OTFlMWItNjAzNy00Y2IxLThmNWUtN2FmOTUyNmM4Y2NiIn0.yMdPJXzDfns5DLyxz2IE6_VT3jApv5EzkN_xZ70yoJYG0eUorIXOWyUJaJET0Xov_EY9lFKWgBh5g80iGNvxCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

