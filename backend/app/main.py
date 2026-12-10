import sqlite3
from datetime import date
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status

from .database import get_db, init_db
from .schemas import (
    BookCreate,
    BookResponse,
    LoanCreate,
    LoanResponse,
    MemberCreate,
    MemberResponse,
)

app = FastAPI(
    title="Scalable Library Platform API",
    description="Zero-cost REST API for managing books, members, and loans.",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup() -> None:
    """Automatically create and seed library.db on server startup."""
    init_db()


@app.get("/api/v1/health", tags=["System"])
def health_check() -> dict:
    return {"status": "healthy", "service": "library-api"}


# --- Books Endpoints ---
@app.get("/api/v1/books", response_model=List[BookResponse], tags=["Books"])
def list_books(
    search: Optional[str] = Query(None, description="Filter by title or author"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: sqlite3.Connection = Depends(get_db),
):
    if search:
        pattern = f"%{search}%"
        rows = db.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? LIMIT ? OFFSET ?",
            (pattern, pattern, limit, offset),
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM books LIMIT ? OFFSET ?", (limit, offset)
        ).fetchall()
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/books",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Books"],
)
def create_book(book: BookCreate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO books (title, author, isbn, published_year) VALUES (?, ?, ?, ?)",
        (book.title, book.author, book.isbn, book.published_year),
    )
    db.commit()
    new_book = db.execute(
        "SELECT * FROM books WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return dict(new_book)


# --- Members Endpoints ---
@app.get("/api/v1/members", response_model=List[MemberResponse], tags=["Members"])
def list_members(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute("SELECT * FROM members").fetchall()
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/members",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Members"],
)
def create_member(member: MemberCreate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO members (name, email, join_date) VALUES (?, ?, ?)",
        (member.name, member.email, member.join_date),
    )
    db.commit()
    new_member = db.execute(
        "SELECT * FROM members WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return dict(new_member)


# --- Loans Endpoints ---
@app.get("/api/v1/loans", response_model=List[LoanResponse], tags=["Loans"])
def list_loans(
    active_only: bool = Query(False, description="Show only unreturned books"),
    db: sqlite3.Connection = Depends(get_db),
):
    if active_only:
        rows = db.execute("SELECT * FROM loans WHERE return_date IS NULL").fetchall()
    else:
        rows = db.execute("SELECT * FROM loans").fetchall()
    return [dict(row) for row in rows]


@app.post(
    "/api/v1/loans",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Loans"],
)
def borrow_book(loan: LoanCreate, db: sqlite3.Connection = Depends(get_db)):
    # 1. Verify book is not already borrowed
    active_loan = db.execute(
        "SELECT id FROM loans WHERE book_id = ? AND return_date IS NULL",
        (loan.book_id,),
    ).fetchone()
    if active_loan:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This book is currently checked out.",
        )

    # 2. Insert loan safely
    try:
        cursor = db.execute(
            "INSERT INTO loans (book_id, member_id, loan_date, return_date) VALUES (?, ?, ?, NULL)",
            (loan.book_id, loan.member_id, loan.loan_date),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid book_id or member_id.",
        )

    new_loan = db.execute(
        "SELECT * FROM loans WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return dict(new_loan)


@app.put("/api/v1/loans/{loan_id}/return", response_model=LoanResponse, tags=["Loans"])
def return_book(loan_id: int, db: sqlite3.Connection = Depends(get_db)):
    loan = db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan record not found.")
    if loan["return_date"] is not None:
        raise HTTPException(status_code=400, detail="Book has already been returned.")

    today_str = date.today().isoformat()
    db.execute("UPDATE loans SET return_date = ? WHERE id = ?", (today_str, loan_id))
    db.commit()

    updated = db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    return dict(updated)
