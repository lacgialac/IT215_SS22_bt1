from pydantic import BaseModel, Field


class UserCredentials(BaseModel):
    """Request body shared by the register and login endpoints."""

    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6, max_length=72)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MessageResponse(BaseModel):
    message: str
