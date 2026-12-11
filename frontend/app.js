const isCodespaces = window.location.hostname.includes("app.github.dev");
const isLocalhost = ["127.0.0.1", "localhost"].includes(window.location.hostname);

const API_BASE = isCodespaces
  ? window.location.origin.replace("-3000.", "-8000.") + "/api/v1"
  : isLocalhost
  ? "http://127.0.0"
  : null;

// Seeded fallback dataset so the live GitHub Pages URL is 100% interactive without a running server
let demoBooks = [
  { id: 1, title: "To Kill a Mockingbird", author: "Harper Lee", isbn: "9780061120084", published_year: 1960 },
  { id: 2, title: "1984", author: "George Orwell", isbn: "9780451524935", published_year: 1949 },
  { id: 3, title: "The Great Gatsby", author: "F. Scott Fitzgerald", isbn: "9780743273565", published_year: 1925 },
  { id: 4, title: "Pride and Prejudice", author: "Jane Austen", isbn: "9780141439518", published_year: 1813 },
  { id: 5, title: "The Catcher in the Rye", author: "J.D. Salinger", isbn: "9780316769488", published_year: 1951 },
  { id: 6, title: "The Hobbit", author: "J.R.R. Tolkien", isbn: "9780547928227", published_year: 1937 },
  { id: 7, title: "Fahrenheit 451", author: "Ray Bradbury", isbn: "9781451673319", published_year: 1953 },
  { id: 8, title: "Brave New World", author: "Aldous Huxley", isbn: "9780060850524", published_year: 1932 },
  { id: 9, title: "The Alchemist", author: "Paulo Coelho", isbn: "9780062315007", published_year: 1988 },
  { id: 10, title: "The Kite Runner", author: "Khaled Hosseini", isbn: "9781594631931", published_year: 2003 },
  { id: 11, title: "Sapiens", author: "Yuval Noah Harari", isbn: "9780062316097", published_year: 2011 },
  { id: 12, title: "Atomic Habits", author: "James Clear", isbn: "9780735211292", published_year: 2018 },
  { id: 13, title: "Dune", author: "Frank Herbert", isbn: "9780441172719", published_year: 1965 },
  { id: 14, title: "The Midnight Library", author: "Matt Haig", isbn: "9780525559474", published_year: 2020 },
  { id: 15, title: "Educated", author: "Tara Westover", isbn: "9780399590504", published_year: 2018 },
];

let demoMembers = [
  { id: 1, name: "Aarav Sharma", email: "aarav.sharma@example.com" },
  { id: 2, name: "Priya Patel", email: "priya.patel@example.com" },
  { id: 3, name: "Rohan Verma", email: "rohan.verma@example.com" },
  { id: 4, name: "Ananya Reddy", email: "ananya.reddy@example.com" },
  { id: 5, name: "Vikram Nair", email: "vikram.nair@example.com" },
];

let demoLoans = [
  { id: 21, book_id: 1, member_id: 3, loan_date: "2026-11-28", return_date: null },
  { id: 22, book_id: 6, member_id: 1, loan_date: "2026-11-30", return_date: null },
  { id: 23, book_id: 12, member_id: 4, loan_date: "2026-12-02", return_date: null },
];

let useDemoMode = !API_BASE;

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.add("hidden"), 4500);
}

function renderDashboard(books, members, activeLoans, modeLabel) {
  const badge = document.getElementById("api-status");
  badge.innerHTML = `<span class="dot"></span>${modeLabel}`;
  badge.classList.add("connected");

  const borrowedBookIds = new Set(activeLoans.map((l) => l.book_id));

  document.getElementById("stat-books").textContent = books.length;
  document.getElementById("stat-members").textContent = members.length;
  document.getElementById("stat-active-loans").textContent = activeLoans.length;

  document.getElementById("book-select").innerHTML = books
    .filter((b) => !borrowedBookIds.has(b.id))
    .map((b) => `<option value="${b.id}">#${b.id} — ${b.title}</option>`)
    .join("");

  document.getElementById("member-select").innerHTML = members
    .map((m) => `<option value="${m.id}">#${m.id} — ${m.name} (${m.email})</option>`)
    .join("");

  document.getElementById("books-table").innerHTML = books
    .map((b) => {
      const isOut = borrowedBookIds.has(b.id);
      return `<tr>
        <td class="mono">#${b.id}</td>
        <td><strong>${b.title}</strong></td>
        <td>${b.author}</td>
        <td class="mono">${b.isbn}</td>
        <td>${b.published_year}</td>
        <td><span class="badge ${isOut ? "badge-out" : "badge-avail"}">${isOut ? "Checked Out" : "Available"}</span></td>
      </tr>`;
    })
    .join("");

  document.getElementById("loans-table").innerHTML = activeLoans
    .map((l) => `<tr>
      <td class="mono">LN-${String(l.id).padStart(4, "0")}</td>
      <td>Book #${l.book_id}</td>
      <td>Member #${l.member_id}</td>
      <td class="mono">${l.loan_date}</td>
      <td><button onclick="returnBook(${l.id})" class="btn btn-return">Process Return</button></td>
    </tr>`)
    .join("");
}

async function loadDashboard(searchQuery = "") {
  if (!useDemoMode && API_BASE) {
    try {
      const [booksRes, membersRes, loansRes] = await Promise.all([
        fetch(`${API_BASE}/books?limit=50${searchQuery ? `&search=${encodeURIComponent(searchQuery)}` : ""}`),
        fetch(`${API_BASE}/members`),
        fetch(`${API_BASE}/loans?active_only=true`),
      ]);
      if (booksRes.ok) {
        renderDashboard(await booksRes.json(), await membersRes.json(), await loansRes.json(), "System Healthy (Live API)");
        return;
      }
    } catch (_) {
      useDemoMode = true;
    }
  }

  const q = searchQuery.toLowerCase();
  const filtered = q
    ? demoBooks.filter((b) => b.title.toLowerCase().includes(q) || b.author.toLowerCase().includes(q))
    : demoBooks;
  renderDashboard(filtered, demoMembers, demoLoans.filter((l) => !l.return_date), "Cloud Sandbox Mode (Live Preview)");
}

document.getElementById("borrow-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const book_id = Number(document.getElementById("book-select").value);
  const member_id = Number(document.getElementById("member-select").value);
  const loan_date = new Date().toISOString().split("T")[0];

  if (!useDemoMode) {
    const res = await fetch(`${API_BASE}/loans`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ book_id, member_id, loan_date }),
    });
    if (res.ok) {
      showToast("Loan committed to SQLite & BOOK_BORROWED published to Apache Kafka.");
      loadDashboard();
    }
    return;
  }

  demoLoans.push({ id: demoLoans.length + 24, book_id, member_id, loan_date, return_date: null });
  showToast("Sandbox: Loan recorded & BOOK_BORROWED Kafka event simulated.");
  loadDashboard();
});

async function returnBook(loanId) {
  if (!useDemoMode) {
    const res = await fetch(`${API_BASE}/loans/${loanId}/return`, { method: "PUT" });
    if (res.ok) {
      showToast(`Loan LN-${String(loanId).padStart(4, "0")} closed & BOOK_RETURNED published to Kafka.`);
      loadDashboard();
    }
    return;
  }

  const loan = demoLoans.find((l) => l.id === loanId);
  if (loan) loan.return_date = new Date().toISOString().split("T")[0];
  showToast(`Sandbox: Loan LN-${String(loanId).padStart(4, "0")} closed & BOOK_RETURNED simulated.`);
  loadDashboard();
}

async function triggerOverdueAlerts() {
  if (!useDemoMode) {
    const res = await fetch(`${API_BASE}/loans/notify-overdue`, { method: "POST" });
    if (res.ok) {
      const data = await res.json();
      showToast(`AWS SQS Queue: Dispatched ${data.queued_count} overdue alert payloads.`);
    }
    return;
  }

  const count = demoLoans.filter((l) => !l.return_date).length;
  showToast(`AWS SQS Sandbox: Dispatched ${count} overdue alert payloads.`);
}

document.getElementById("search-input").addEventListener("input", (e) => {
  loadDashboard(e.target.value);
});

loadDashboard();
