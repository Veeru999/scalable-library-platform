const API_BASE = window.location.hostname.includes("app.github.dev")
  ? window.location.origin.replace("-3000.", "-8000.") + "/api/v1"
  : "http://127.0.0";

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.add("hidden"), 4500);
}

async function loadDashboard(searchQuery = "") {
  try {
    const healthRes = await fetch(`${API_BASE}/health`);
    if (healthRes.ok) {
      const badge = document.getElementById("api-status");
      badge.innerHTML = `<span class="dot"></span>System Healthy (API v1)`;
      badge.classList.add("connected");
    }

    const [booksRes, membersRes, loansRes] = await Promise.all([
      fetch(`${API_BASE}/books?limit=50${searchQuery ? `&search=${encodeURIComponent(searchQuery)}` : ""}`),
      fetch(`${API_BASE}/members`),
      fetch(`${API_BASE}/loans?active_only=true`),
    ]);

    const books = await booksRes.json();
    const members = await membersRes.json();
    const activeLoans = await loansRes.json();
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
  } catch (err) {
    console.error(err);
    showToast("Backend unreachable on port 8000. Verify FastAPI is running and port 8000 is Public.");
  }
}

document.getElementById("borrow-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const book_id = Number(document.getElementById("book-select").value);
  const member_id = Number(document.getElementById("member-select").value);
  const loan_date = new Date().toISOString().split("T")[0];

  const res = await fetch(`${API_BASE}/loans`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ book_id, member_id, loan_date }),
  });

  if (res.ok) {
    showToast("Loan committed to SQLite & BOOK_BORROWED published to Apache Kafka.");
    loadDashboard();
  } else {
    const err = await res.json();
    showToast(`Transaction rejected: ${err.detail}`);
  }
});

async function returnBook(loanId) {
  const res = await fetch(`${API_BASE}/loans/${loanId}/return`, { method: "PUT" });
  if (res.ok) {
    showToast(`Loan LN-${String(loanId).padStart(4, "0")} closed & BOOK_RETURNED published to Kafka.`);
    loadDashboard();
  }
}

async function triggerOverdueAlerts() {
  const res = await fetch(`${API_BASE}/loans/notify-overdue`, { method: "POST" });
  if (res.ok) {
    const data = await res.json();
    showToast(`AWS SQS Queue: Dispatched ${data.queued_count} overdue alert payloads.`);
  }
}

document.getElementById("search-input").addEventListener("input", (e) => {
  loadDashboard(e.target.value);
});

loadDashboard();
