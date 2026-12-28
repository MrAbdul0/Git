const API_BASE = ""; // Same-origin: FastAPI serves both this page and /leads.
// Authentication elements
const authElements = {
  screen: document.getElementById("authScreen"),
  app: document.getElementById("appShell"),

  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),

  loginEmail: document.getElementById("loginEmail"),
  loginPassword: document.getElementById("loginPassword"),
  loginError: document.getElementById("loginError"),

  registerUsername: document.getElementById("registerUsername"),
  registerEmail: document.getElementById("registerEmail"),
  registerPassword: document.getElementById("registerPassword"),
  registerError: document.getElementById("registerError")
};

// Temporarily store the JWT for the current browser session
let accessToken = sessionStorage.getItem("accessToken");
let refreshPromise = null;
const elements = {
  table: document.getElementById("leadsTableBody"),
  total: document.getElementById("totalLeads"),
  waiting: document.getElementById("waitingLeads"),
  followups: document.getElementById("followupLeads"),
  callNow: document.getElementById("callNowLeads"),
  count: document.getElementById("leadCount"),
  summary: document.getElementById("tableSummary"),
  connection: document.getElementById("connectionStatus"),
  search: document.getElementById("searchInput"),
  filter: document.getElementById("actionFilter"),
  modal: document.getElementById("leadModal"),
  form: document.getElementById("leadForm"),
  modalTitle: document.getElementById("modalTitle"),
  modalSubtitle: document.getElementById("modalSubtitle"),
  prospect: document.getElementById("prospectInput"),
  product: document.getElementById("productInput"),
  phoneNumber: document.getElementById("phoneNumberInput"),
  date: document.getElementById("dateInput"),
  error: document.getElementById("formError"),
  save: document.getElementById("saveButton"),
  toast: document.getElementById("toast")
};

let leads = [];
let editingLeadId = null;
let toastTimer = null;

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}

function classifyAction(action) {
  const text = String(action ?? "").toLowerCase();
  if (text.includes("don't contact") || text.includes("dont contact") || text.includes("wait")) {
    return { key: "waiting", label: "Waiting" };
  }
  if (text.includes("first follow") || text.includes("second follow")) {
    return { key: "followup", label: "Follow-up" };
  }
  if (text.includes("call now")) return { key: "call", label: "Call now" };
  return { key: "unknown", label: action || "Not specified" };
}

function formatDate(value) {
  if (!value) return "—";
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat(undefined, { day: "2-digit", month: "short", year: "numeric" }).format(date);
}

function setConnection(connected) {
  elements.connection.classList.toggle("offline", !connected);
  elements.connection.innerHTML = connected
    ? '<span class="status-dot"></span> API connected'
    : '<span class="status-dot"></span> API unavailable';
}

function showToast(message, isError = false) {
  elements.toast.textContent = message;
  elements.toast.classList.toggle("error", isError);
  elements.toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => elements.toast.classList.remove("show"), 3300);
}

async function refreshAccessToken() {

  if (!refreshPromise) {

    refreshPromise = (async () => {

      try {
        const response = await fetch(`${API_BASE}/refresh`, {
          method: "POST",
          credentials: "same-origin"
        });

        if (!response.ok) {
          return false;
        }

        const payload = await response.json();

        if (!payload.access_token) {
          return false;
        }

        accessToken = payload.access_token;

        sessionStorage.setItem("accessToken", accessToken);

        return true;

      } catch (error) {
        return false;
      }

    })().finally(() => {
      refreshPromise = null;
    });
  }

  return refreshPromise;
}

async function apiRequest(path, options = {}, hasRetried = false) {
  let response;

  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: {
        ...(options.body ? { "Content-Type": "application/json" } : {}),
        ...(accessToken
          ? { "Authorization": `Bearer ${accessToken}` }
          : {}),
        ...(options.headers || {})
      }
    });

  } catch (error) {
    throw new Error("Cannot reach the API. Check that your FastAPI server is running.");
  }

  // If access token has expired, attempt to refresh it
  if (
    response.status === 401 &&
    !hasRetried &&
    accessToken &&
    path !== "/refresh"
  ) {

    const refreshed = await refreshAccessToken();

    if (refreshed) {
      return apiRequest(path, options, true);
    }

    accessToken = null;
    sessionStorage.removeItem("accessToken");

    throw new Error("Your session has expired. Please log in again.");
  }

  const payload = response.status === 204
    ? null
    : await response.json().catch(() => null);

  if (!response.ok) {
    const detail = payload?.detail || payload?.message || `Request failed (${response.status}).`;

    throw new Error(
      typeof detail === "string" ? detail : JSON.stringify(detail)
    );
  }

  return payload;
}

async function loadLeads() {
  elements.table.innerHTML = '<tr><td colspan="7" class="loading-cell"><span class="loader"></span> Loading your leads…</td></tr>';
  try {
    const data = await apiRequest("/leads");
    if (!Array.isArray(data)) throw new Error("The GET /leads endpoint did not return a list.");
    leads = data;
    setConnection(true);
    renderDashboard();
    renderTable();
  } catch (error) {
    setConnection(false);
    elements.table.innerHTML = `<tr><td colspan="8" class="empty-cell"><div class="empty-title">Couldn't load your leads</div><div class="empty-hint">${escapeHTML(error.message)}</div></td></tr>`;
    elements.total.textContent = "—";
    elements.waiting.textContent = "—";
    elements.followups.textContent = "—";
    elements.callNow.textContent = "—";
    showToast(error.message, true);
  }
}

function renderDashboard() {
  const classified = leads.map(lead => classifyAction(lead.action));
  elements.total.textContent = leads.length;
  elements.waiting.textContent = classified.filter(item => item.key === "waiting").length;
  elements.followups.textContent = classified.filter(item => item.key === "followup").length;
  elements.callNow.textContent = classified.filter(item => item.key === "call").length;
  elements.count.textContent = leads.length;
}

function renderTable() {
  const query = elements.search.value.trim().toLowerCase();
  const filter = elements.filter.value;
  const visible = leads.filter(lead => {
    const matchesText = `${lead.prospect ?? ""} ${lead.product ?? ""}`.toLowerCase().includes(query);
    const action = classifyAction(lead.action);
    const matchesFilter = filter === "all" || action.key === filter || (filter === "followup" && action.key === "followup");
    return matchesText && matchesFilter;
  });

  if (!visible.length) {
    const hasLeads = leads.length > 0;
    elements.table.innerHTML = `<tr><td colspan="8" class="empty-cell"><div class="empty-title">${hasLeads ? "No matching leads" : "Your pipeline is empty"}</div><div class="empty-hint">${hasLeads ? "Try changing your search or filter." : "Add your first prospect to get started."}</div></td></tr>`;
  } else {
    elements.table.innerHTML = visible.map(lead => {
      const action = classifyAction(lead.action);
      const name = String(lead.prospect ?? "?").trim();
      const initials = name.split(/\s+/).filter(Boolean).slice(0, 2).map(part => part[0]).join("").toUpperCase() || "?";
      return `<tr>
        <td>${escapeHTML(lead.id)}</td>
        <td><div class="prospect-cell"><span class="avatar">${escapeHTML(initials)}</span><span>${escapeHTML(lead.prospect)}</span></div></td>
        <td class="product-cell">${escapeHTML(lead.product)}</td>
        <td class="phone-cell">${escapeHTML(lead.phone_number || "—")}</td>
        <td class="date-cell">${escapeHTML(formatDate(lead.last_contacted))}</td>
        <td class="days-cell">${lead.days_last_contacted == null ? "—" : escapeHTML(lead.days_last_contacted)}</td>
        <td><span class="badge ${action.key}">${escapeHTML(action.label)}</span></td>
        <td><div class="row-actions">
          <button class="row-button" data-action="edit" data-id="${escapeHTML(lead.id)}">Edit</button>
          <button class="row-button delete" data-action="delete" data-id="${escapeHTML(lead.id)}">Delete</button>
        </div></td>
      </tr>`;
    }).join("");
  }

  elements.summary.textContent = `Showing ${visible.length} of ${leads.length} lead${leads.length === 1 ? "" : "s"}`;
}

function openModal(lead = null) {
  editingLeadId = lead ? lead.id : null;
  elements.form.reset();
  elements.error.hidden = true;
  elements.error.textContent = "";
  elements.modalTitle.textContent = lead ? "Update lead" : "Add a new lead";
  elements.modalSubtitle.textContent = lead ? `Editing lead #${lead.id}` : "Enter the prospect information below.";
  elements.save.textContent = lead ? "Save changes" : "Save lead";
  elements.prospect.value = lead?.prospect ?? "";
  elements.product.value = lead?.product ?? "";
  elements.phoneNumber.value = lead?.phone_number ?? "";
  elements.date.value = lead?.last_contacted ?? new Date().toISOString().slice(0, 10);
  elements.date.max = new Date().toISOString().slice(0, 10);
  elements.modal.hidden = false;
  setTimeout(() => elements.prospect.focus(), 0);
}

function closeModal() {
  elements.modal.hidden = true;
  editingLeadId = null;
}

async function submitLead(event) {
  event.preventDefault();
  const body = {
    prospect: elements.prospect.value.trim(),
    product: elements.product.value.trim(),
    phone_number: elements.phoneNumber.value.trim() || null,
    last_contacted: elements.date.value
  };
  if (!body.prospect || !body.product || !body.last_contacted) {
    elements.error.textContent = "Please complete the prospect, product, and contact date fields.";
    elements.error.hidden = false;
    return;
  }
  if (body.last_contacted > new Date().toISOString().slice(0, 10)) {
    elements.error.textContent = "The contact date cannot be in the future.";
    elements.error.hidden = false;
    return;
  }

  elements.save.disabled = true;
  elements.save.textContent = editingLeadId ? "Saving…" : "Creating…";
  try {
    if (editingLeadId !== null) {
      await apiRequest(`/leads/${encodeURIComponent(editingLeadId)}`, { method: "PUT", body: JSON.stringify(body) });
      showToast("Lead updated successfully.");
    } else {
      await apiRequest("/leads", { method: "POST", body: JSON.stringify(body) });
      showToast("Lead created successfully.");
    }
    closeModal();
    await loadLeads();
  } catch (error) {
    elements.error.textContent = error.message;
    elements.error.hidden = false;
  } finally {
    elements.save.disabled = false;
    elements.save.textContent = editingLeadId !== null ? "Save changes" : "Save lead";
  }
}

async function handleTableClick(event) {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const id = button.dataset.id;
  const lead = leads.find(item => String(item.id) === String(id));
  if (button.dataset.action === "edit") {
    if (lead) openModal(lead);
    return;
  }
  if (button.dataset.action === "delete") {
    if (!lead) return;
    const confirmed = window.confirm(`Delete the lead for ${lead.prospect} (ID ${lead.id})? This cannot be undone.`);
    if (!confirmed) return;
    button.disabled = true;
    try {
      await apiRequest(`/leads/${encodeURIComponent(id)}`, { method: "DELETE" });
      showToast("Lead deleted successfully.");
      await loadLeads();
    } catch (error) {
      showToast(error.message, true);
      button.disabled = false;
    }
  }
}

// =========================
// AUTHENTICATION FUNCTIONS
// =========================

function showLoginForm() {
  authElements.loginForm.hidden = false;
  authElements.registerForm.hidden = true;

  document.getElementById("authTitle").textContent = "Welcome back";
  document.getElementById("authSubtitle").textContent =
    "Log in to manage your prospects.";
}

function showRegisterForm() {
  authElements.loginForm.hidden = true;
  authElements.registerForm.hidden = false;

  document.getElementById("authTitle").textContent = "Create your account";
  document.getElementById("authSubtitle").textContent =
    "Start managing your prospects with LeadDesk.";
}


// REGISTER USER

async function registerUser(event) {
  event.preventDefault();

  authElements.registerError.hidden = true;

  const userData = {
    username: authElements.registerUsername.value.trim(),
    email: authElements.registerEmail.value.trim(),
    password: authElements.registerPassword.value
  };

  try {
    await apiRequest("/register", {
      method: "POST",
      body: JSON.stringify(userData)
    });

    // Registration succeeded.
    // Return the user to the login form.

    authElements.loginEmail.value = userData.email;
    authElements.registerForm.reset();

    showLoginForm();

    alert("Account created successfully. You can now log in.");

  } catch (error) {
    authElements.registerError.textContent = error.message;
    authElements.registerError.hidden = false;
  }
}


// LOG IN USER

async function loginUser(event) {
  event.preventDefault();

  authElements.loginError.hidden = true;

  const loginData = {
    email: authElements.loginEmail.value.trim(),
    password: authElements.loginPassword.value
  };

  try {
    const result = await apiRequest("/login", {
      method: "POST",
      body: JSON.stringify(loginData)
    });

    // Save the JWT returned by FastAPI.

    accessToken = result.access_token;

    sessionStorage.setItem("accessToken", accessToken);

    // Hide authentication screen and show dashboard.

    authElements.screen.hidden = true;
    authElements.app.hidden = false;

    authElements.loginForm.reset();

    // Load this user's leads.

    await loadLeads();

  } catch (error) {
    authElements.loginError.textContent = error.message;
    authElements.loginError.hidden = false;
  }
}

async function logoutUser() {

  try {
    await fetch(`${API_BASE}/logout`, {
      method: "POST",
      credentials: "same-origin"
    });

  } catch (error) {
    console.error("Logout request failed:", error);

  } finally {

    // Remove JWT from memory
    accessToken = null;

    // Remove JWT from session storage
    sessionStorage.removeItem("accessToken");

    // Hide dashboard
    authElements.app.hidden = true;

    // Display login screen
    authElements.screen.hidden = false;

    // Reset forms
    authElements.loginForm.reset();
    authElements.registerForm.reset();

    // Clear previous error messages
    authElements.loginError.hidden = true;
    authElements.registerError.hidden = true;

    // Return to login form
    showLoginForm();
  }
}

document.getElementById("addLeadButton").addEventListener("click", () => openModal());
document.getElementById("closeModalButton").addEventListener("click", closeModal);
document.getElementById("cancelButton").addEventListener("click", closeModal);
document.getElementById("refreshButton").addEventListener("click", loadLeads);
elements.form.addEventListener("submit", submitLead);
elements.table.addEventListener("click", handleTableClick);
elements.search.addEventListener("input", renderTable);
elements.filter.addEventListener("change", renderTable);
elements.modal.addEventListener("click", event => { if (event.target === elements.modal) closeModal(); });
document.addEventListener("keydown", event => { if (event.key === "Escape" && !elements.modal.hidden) closeModal(); });

document.getElementById("showRegister")
  .addEventListener("click", showRegisterForm);

document.getElementById("showLogin")
  .addEventListener("click", showLoginForm);

authElements.registerForm.addEventListener("submit", registerUser);

authElements.loginForm.addEventListener("submit", loginUser);

document.getElementById("logoutButton")
  .addEventListener("click", logoutUser);

// Check whether a login token already exists.

if (accessToken) {
  authElements.screen.hidden = true;
  authElements.app.hidden = false;

  loadLeads();
} else {
  authElements.screen.hidden = false;
  authElements.app.hidden = true;
}