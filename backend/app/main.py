import sqlite3
from datetime import date
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from .aws_service import queue_overdue_alert
from .database import get_db, init_db
from .events import publish_loan_event
from .schemas import (
    BookCreate, BookResponse, LoanCreate, LoanResponse, MemberCreate, MemberResponse,
)

app = FastAPI(title="Scalable Library Platform API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup() -> None:
    init_db()

@app.get("/api/v1/health", tags=["System"])
def health_check() -> dict:
    return {"status": "healthy", "service": "library-api"}

@app.get("/api/v1/books", response_model=List[BookResponse], tags=["Books"])
def list_books(
    search: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: sqlite3.Connection = Depends(get_db),
):
    if search:
        p = f"%{search}%"
        rows = db.execute("SELECT * FROM books WHERE title LIKE ? OR author LIKE ? LIMIT ? OFFSET ?", (p, p, limit, offset)).fetchall()
    else:
        rows = db.execute("SELECT * FROM books LIMIT ? OFFSET ?", (limit, offset)).fetchall()
    return [dict(row) for row in rows]

@app.post("/api/v1/books", response_model=BookResponse, status_code=201, tags=["Books"])
def create_book(book: BookCreate, db: sqlite3.Connection = Depends(get_db)):
    cur = db.execute("INSERT INTO books (title, author, isbn, published_year) VALUES (?, ?, ?, ?)", (book.title, book.author, book.isbn, book.published_year))
    db.commit()
    return dict(db.execute("SELECT * FROM books WHERE id = ?", (cur.lastrowid,)).fetchone())

@app.get("/api/v1/members", response_model=List[MemberResponse], tags=["Members"])
def list_members(db: sqlite3.Connection = Depends(get_db)):
    return [dict(row) for row in db.execute("SELECT * FROM members").fetchall()]

@app.post("/api/v1/members", response_model=MemberResponse, status_code=201, tags=["Members"])
def create_member(member: MemberCreate, db: sqlite3.Connection = Depends(get_db)):
    cur = db.execute("INSERT INTO members (name, email, join_date) VALUES (?, ?, ?)", (member.name, member.email, member.join_date))
    db.commit()
    return dict(db.execute("SELECT * FROM members WHERE id = ?", (cur.lastrowid,)).fetchone())

@app.get("/api/v1/loans", response_model=List[LoanResponse], tags=["Loans"])
def list_loans(active_only: bool = Query(False), db: sqlite3.Connection = Depends(get_db)):
    q = "SELECT * FROM loans WHERE return_date IS NULL" if active_only else "SELECT * FROM loans"
    return [dict(row) for row in db.execute(q).fetchall()]

@app.post("/api/v1/loans", response_model=LoanResponse, status_code=201, tags=["Loans"])
def borrow_book(loan: LoanCreate, db: sqlite3.Connection = Depends(get_db)):
    if db.execute("SELECT id FROM loans WHERE book_id = ? AND return_date IS NULL", (loan.book_id,)).fetchone():
        raise HTTPException(status_code=409, detail="This book is currently checked out.")
    try:
        cur = db.execute("INSERT INTO loans (book_id, member_id, loan_date, return_date) VALUES (?, ?, ?, NULL)", (loan.book_id, loan.member_id, loan.loan_date))
        db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=404, detail="Invalid book_id or member_id.")
    new_loan = dict(db.execute("SELECT * FROM loans WHERE id = ?", (cur.lastrowid,)).fetchone())
    publish_loan_event("BOOK_BORROWED", new_loan)
    return new_loan

@app.put("/api/v1/loans/{loan_id}/return", response_model=LoanResponse, tags=["Loans"])
def return_book(loan_id: int, db: sqlite3.Connection = Depends(get_db)):
    loan = db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan record not found.")
    if loan["return_date"] is not None:
        raise HTTPException(status_code=400, detail="Book has already been returned.")
    db.execute("UPDATE loans SET return_date = ? WHERE id = ?", (date.today().isoformat(), loan_id))
    db.commit()
    updated = dict(db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone())
    publish_loan_event("BOOK_RETURNED", updated)
    return updated

@app.post("/api/v1/loans/notify-overdue", tags=["AWS Integration"])
def trigger_overdue_notifications(db: sqlite3.Connection = Depends(get_db)):
    active_loans = db.execute("SELECT * FROM loans WHERE return_date IS NULL").fetchall()
    results = [queue_overdue_alert(r["id"], r["member_id"], r["book_id"]) for r in active_loans]
    return {"queued_count": len(results), "results": results}
@app.delete("/api/v1/books/{book_id}", status_code=204, tags=["Books"])
def delete_book(book_id: int, db: sqlite3.Connection = Depends(get_db)):
    if db.execute("SELECT id FROM loans WHERE book_id = ? AND return_date IS NULL", (book_id,)).fetchone():
        raise HTTPException(status_code=409, detail="Cannot delete a book that is currently checked out.")
    db.execute("DELETE FROM loans WHERE book_id = ?", (book_id,))
    cur = db.execute("DELETE FROM books WHERE id = ?", (book_id,))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Book not found.")

@app.delete("/api/v1/members/{member_id}", status_code=204, tags=["Members"])
def delete_member(member_id: int, db: sqlite3.Connection = Depends(get_db)):
    if db.execute("SELECT id FROM loans WHERE member_id = ? AND return_date IS NULL", (member_id,)).fetchone():
        raise HTTPException(status_code=409, detail="Cannot delete a member with active loans.")
    db.execute("DELETE FROM loans WHERE member_id = ?", (member_id,))
    cur = db.execute("DELETE FROM members WHERE id = ?", (member_id,))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Member not found.")
