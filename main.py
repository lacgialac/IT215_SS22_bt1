from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import bt1.models as models  # Imports User so SQLAlchemy registers its table metadata.
from bt1.auth import create_access_token, get_current_username, hash_password, verify_password
from bt1.database import Base, engine, get_db
from bt1.models import User
from bt1.schemas import MessageResponse, TokenResponse, UserCredentials

app = FastAPI(title="DevConnect Authentication API")


@app.on_event("startup")
def create_database_tables() -> None:
    """Create the users table when it does not already exist."""
    Base.metadata.create_all(bind=engine)


@app.post(
    "/api/register",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(credentials: UserCredentials, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == credentials.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already registered",
        )

    user = User(
        username=credentials.username,
        hashed_password=hash_password(credentials.password),
    )
    db.add(user)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already registered",
        ) from exc

    return {"message": "User registered successfully"}


@app.post("/api/login", response_model=TokenResponse)
def login(credentials: UserCredentials, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == credentials.username).first()
    invalid_credentials = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not user or not verify_password(credentials.password, user.hashed_password):
        raise invalid_credentials

    return {
        "access_token": create_access_token(user.username),
        "token_type": "bearer",
    }


@app.get("/api/profile", response_model=MessageResponse)
def profile(current_username: str = Depends(get_current_username)):
    return {"message": f"Welcome, {current_username}!"}
