// Automatically detect Codespaces forwarded URL or localhost
const API_BASE = window.location.hostname.includes("app.github.dev")
  ? window.location.origin.replace("-3000.", "-8000.") + "/api/v1"
  : "http://127.0.0";

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  setTimeout(() => el.classList.add("hidden"), 4500);
}

async function loadDashboard(searchQuery = "") {
  try {
    const healthRes = await fetch(`${API_BASE}/health`);
    if (healthRes.ok) {
      const badge = document.getElementById("api-status");
      badge.textContent = "API Connected";
      badge.className = "px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500 text-white";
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

    // Update KPI cards
    document.getElementById("stat-books").textContent = books.length;
    document.getElementById("stat-members").textContent = members.length;
    document.getElementById("stat-active-loans").textContent = activeLoans.length;

    // Populate dropdowns
    document.getElementById("book-select").innerHTML = books
      .filter((b) => !borrowedBookIds.has(b.id))
      .map((b) => `<option value="${b.id}">#${b.id} - ${b.title}</option>`)
      .join("");

    document.getElementById("member-select").innerHTML = members
      .map((m) => `<option value="${m.id}">#${m.id} - ${m.name}</option>`)
      .join("");

    // Render Books table
    document.getElementById("books-table").innerHTML = books
      .map((b) => {
        const isOut = borrowedBookIds.has(b.id);
        return `<tr>
          <td class="py-2 font-mono">${b.id}</td>
          <td class="py-2 font-medium">${b.title}</td>
          <td class="py-2 text-slate-600">${b.author}</td>
          <td class="py-2">${b.published_year}</td>
          <td class="py-2">
            <span class="px-2 py-0.5 rounded text-xs font-semibold ${isOut ? "bg-amber-100 text-amber-800" : "bg-emerald-100 text-emerald-800"}">
              ${isOut ? "Checked Out" : "Available"}
            </span>
          </td>
        </tr>`;
      })
      .join("");

    // Render Active Loans table
    document.getElementById("loans-table").innerHTML = activeLoans
      .map((l) => `<tr>
        <td class="py-2 font-mono">#${l.id}</td>
        <td class="py-2">Book #${l.book_id}</td>
        <td class="py-2">Member #${l.member_id}</td>
        <td class="py-2">${l.loan_date}</td>
        <td class="py-2">
          <button onclick="returnBook(${l.id})" class="bg-slate-800 hover:bg-slate-900 text-white px-3 py-1 rounded text-xs">
            Return Book
          </button>
        </td>
      </tr>`)
      .join("");
  } catch (err) {
    console.error(err);
    showToast("Could not connect to backend API on port 8000. Make sure FastAPI is running and port 8000 is Public!");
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
    showToast("Book borrowed! Apache Kafka BOOK_BORROWED event published.");
    loadDashboard();
  } else {
    const err = await res.json();
    showToast(`Error: ${err.detail}`);
  }
});

async function returnBook(loanId) {
  const res = await fetch(`${API_BASE}/loans/${loanId}/return`, { method: "PUT" });
  if (res.ok) {
    showToast(`Loan #${loanId} returned! Apache Kafka BOOK_RETURNED event published.`);
    loadDashboard();
  }
}

async function triggerOverdueAlerts() {
  const res = await fetch(`${API_BASE}/loans/notify-overdue`, { method: "POST" });
  if (res.ok) {
    const data = await res.json();
    showToast(`AWS SQS Integration: Queued ${data.queued_count} overdue alert notifications!`);
  }
}

document.getElementById("search-input").addEventListener("input", (e) => {
  loadDashboard(e.target.value);
});

loadDashboard();
