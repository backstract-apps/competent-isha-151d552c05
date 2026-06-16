

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-2e8a993c880441a79fc432f4bd174c01-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE1OTcwMDgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjZjc0LWU2MDEtN2Y5OC1iMWJhLTY4ZTVhNmQ3ODVjYSJdfSwicnciOnsibnMiOlsiMDE5ZWNmNzQtZTYwMS03Zjk4LWIxYmEtNjhlNWE2ZDc4NWNhIl19fSwicmlkIjoiZjk0YTExZWItYWY5MS00NDI4LTkwYTEtZGJiZGMxNjhhNzY3In0.Zj_GIqdIdjBg66gelkw3NSktVQ8vATZvewNk1HlJpJ-B5fbNxWAQ89y-FOm_XC6zG-Pw5jalo2_i6lKiUa8ICw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

