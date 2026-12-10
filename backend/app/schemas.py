from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# --- Book Schemas ---
class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=150)
    isbn: str = Field(..., min_length=10, max_length=13)
    published_year: int = Field(..., ge=1000, le=2030)


class BookResponse(BookCreate):
    id: int


# --- Member Schemas ---
class MemberCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., min_length=5, max_length=150)
    join_date: str


class MemberResponse(MemberCreate):
    id: int


# --- Loan Schemas ---
class LoanCreate(BaseModel):
    book_id: int
    member_id: int
    loan_date: str


class LoanResponse(BaseModel):
    id: int
    book_id: int
    member_id: int
    loan_date: str
    return_date: Optional[str] = None
