/* SpendWise - Central API Client for FastAPI Backend */

(function () {
  "use strict";

  const TOKEN_KEY = "spendwise_token";
  const USER_KEY = "spendwise_user";

  function resolveApiBaseUrl() {
    if (typeof window.SPENDWISE_API_BASE === "string" && window.SPENDWISE_API_BASE.trim()) {
      return window.SPENDWISE_API_BASE.replace(/\/+$/, "");
    }
    const { protocol, hostname, port, origin } = window.location;
    if (protocol === "file:" || port === "5500" || port === "3000" || port === "5173") {
      return "http://127.0.0.1:8000";
    }
    if ((hostname === "127.0.0.1" || hostname === "localhost") && port !== "8000") {
      return "http://127.0.0.1:8000";
    }
    return origin;
  }

  const API_BASE_URL = resolveApiBaseUrl();

  function getToken() {
    return window.localStorage.getItem(TOKEN_KEY);
  }

  function getStoredUser() {
    try {
      const raw = window.localStorage.getItem(USER_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function setSession(token, user) {
    if (token) {
      window.localStorage.setItem(TOKEN_KEY, token);
    }
    if (user) {
      window.localStorage.setItem(USER_KEY, JSON.stringify(user));
    }
  }

  function clearSession() {
    window.localStorage.removeItem(TOKEN_KEY);
    window.localStorage.removeItem(USER_KEY);
  }

  function extractErrorMessage(payload, fallback) {
    if (!payload) return fallback;
    if (typeof payload.detail === "string" && payload.detail.trim()) {
      return payload.detail;
    }
    if (Array.isArray(payload.detail) && payload.detail.length > 0) {
      const first = payload.detail[0];
      const msg = first && first.msg ? first.msg : fallback;
      return String(msg).replace(/^Value error,\s*/i, "");
    }
    return fallback;
  }

  function buildQueryString(params) {
    if (!params) return "";
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && String(value).trim() !== "") {
        qs.set(key, String(value).trim());
      }
    });
    const encoded = qs.toString();
    return encoded ? `?${encoded}` : "";
  }

  async function request(path, options = {}) {
    const {
      method = "GET",
      body = null,
      auth = true,
      redirectOn401 = true,
    } = options;

    const headers = {};
    if (body !== null) {
      headers["Content-Type"] = "application/json";
    }
    if (auth) {
      const token = getToken();
      if (token) {
        headers["Authorization"] = `Bearer ${token}`;
      }
    }

    let response;
    try {
      response = await fetch(`${API_BASE_URL}${path}`, {
        method,
        headers,
        body: body !== null ? JSON.stringify(body) : undefined,
      });
    } catch {
      throw new Error(
        `Cannot connect to the SpendWise backend at ${API_BASE_URL}. Make sure uvicorn is running.`
      );
    }

    if (response.status === 204) {
      return null;
    }

    let data = null;
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
      data = await response.json().catch(() => null);
    }

    if (!response.ok) {
      if (response.status === 401 && redirectOn401) {
        clearSession();
        if (!window.location.pathname.endsWith("login.html")) {
          window.location.replace("login.html");
        }
      }
      const message = extractErrorMessage(
        data,
        `Request failed with status ${response.status}.`
      );
      const err = new Error(message);
      err.status = response.status;
      throw err;
    }

    return data;
  }

  async function downloadCsv(params = {}) {
    const token = getToken();
    const headers = token ? { Authorization: `Bearer ${token}` } : {};
    const query = buildQueryString(params);

    let response;
    try {
      response = await fetch(`${API_BASE_URL}/api/reports/export-csv${query}`, {
        method: "GET",
        headers,
      });
    } catch {
      throw new Error(
        `Cannot connect to the SpendWise backend at ${API_BASE_URL}. Make sure uvicorn is running.`
      );
    }

    if (!response.ok) {
      if (response.status === 401) {
        clearSession();
        window.location.replace("login.html");
      }
      const errData = await response.json().catch(() => null);
      throw new Error(extractErrorMessage(errData, "Failed to export CSV report."));
    }

    const blob = await response.blob();
    const disposition = response.headers.get("content-disposition") || "";
    const match = disposition.match(/filename="?([^"]+)"?/i);
    const filename = match ? match[1] : "spendwise_expenses.csv";

    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
    return filename;
  }

  window.SpendWiseAPI = {
    API_BASE_URL,
    getToken,
    getStoredUser,
    setSession,
    clearSession,
    register(payload) {
      return request("/api/auth/register", {
        method: "POST",
        body: payload,
        auth: false,
        redirectOn401: false,
      });
    },
    login(payload) {
      return request("/api/auth/login", {
        method: "POST",
        body: payload,
        auth: false,
        redirectOn401: false,
      });
    },
    me() {
      return request("/api/auth/me");
    },
    getExpenses(params = {}) {
      return request(`/api/expenses${buildQueryString(params)}`);
    },
    createExpense(payload) {
      return request("/api/expenses", { method: "POST", body: payload });
    },
    updateExpense(id, payload) {
      return request(`/api/expenses/${encodeURIComponent(id)}`, {
        method: "PUT",
        body: payload,
      });
    },
    deleteExpense(id) {
      return request(`/api/expenses/${encodeURIComponent(id)}`, {
        method: "DELETE",
      });
    },
    getBudget(params = {}) {
      return request(`/api/budget${buildQueryString(params)}`);
    },
    createBudget(payload) {
      return request("/api/budget", { method: "POST", body: payload });
    },
    updateBudget(id, payload) {
      return request(`/api/budget/${encodeURIComponent(id)}`, {
        method: "PUT",
        body: payload,
      });
    },
    getMonthlyAnalytics(year) {
      return request(`/api/analytics/monthly${buildQueryString({ year })}`);
    },
    getCategoryAnalytics(month, year) {
      return request(`/api/analytics/category${buildQueryString({ month, year })}`);
    },
    getSummary(month, year) {
      return request(`/api/analytics/summary${buildQueryString({ month, year })}`);
    },
    exportCsv: downloadCsv,
  };
})();
