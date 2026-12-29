/* SpendWise - Transactions CRUD, Search, Filter, Sort & CSV Export */

(function () {
  "use strict";

  let currentTransactions = [];
  let pendingDeleteId = null;
  let searchTimer = null;

  function todayIsoDate() {
    const now = new Date();
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
  }

  function setFormAlert(message) {
    const el = document.getElementById("transactionFormAlert");
    if (!el) return;
    if (!message) {
      el.textContent = "";
      el.classList.add("hidden");
      return;
    }
    el.className = "form-alert form-alert-error";
    el.textContent = message;
  }

  function setFieldError(inputId, errorId, message) {
    const input = document.getElementById(inputId);
    const error = document.getElementById(errorId);
    if (error) error.textContent = message || "";
    if (input) {
      input.classList.toggle("is-invalid", Boolean(message));
      input.setAttribute("aria-invalid", message ? "true" : "false");
    }
  }

  function clearFormErrors() {
    setFormAlert("");
    setFieldError("txTitle", "txTitleError", "");
    setFieldError("txAmount", "txAmountError", "");
    setFieldError("txDate", "txDateError", "");
    setFieldError("txCategory", "txCategoryError", "");
  }

  function openAddModal() {
    clearFormErrors();
    document.getElementById("transactionModalTitle").textContent = "Add Transaction";
    document.getElementById("saveTransactionBtn").textContent = "Save Transaction";
    document.getElementById("transactionId").value = "";
    document.getElementById("txTitle").value = "";
    document.getElementById("txAmount").value = "";
    document.getElementById("txCategory").value = "";
    document.getElementById("txDate").value = todayIsoDate();
    document.getElementById("txDescription").value = "";
    window.SpendWiseUI.openDialog(document.getElementById("transactionModal"));
  }

  function openEditModal(tx) {
    clearFormErrors();
    document.getElementById("transactionModalTitle").textContent = "Edit Transaction";
    document.getElementById("saveTransactionBtn").textContent = "Update Transaction";
    document.getElementById("transactionId").value = String(tx.id);
    document.getElementById("txTitle").value = tx.title;
    document.getElementById("txAmount").value = String(tx.amount);
    document.getElementById("txCategory").value = tx.category;
    document.getElementById("txDate").value = tx.expense_date;
    document.getElementById("txDescription").value = tx.description || "";
    window.SpendWiseUI.openDialog(document.getElementById("transactionModal"));
  }

  function openDeleteModal(tx) {
    pendingDeleteId = tx.id;
    document.getElementById("deleteConfirmText").textContent =
      `Delete "${tx.title}" (${window.SpendWiseUI.formatINR(tx.amount)})? This action cannot be undone.`;
    window.SpendWiseUI.openDialog(document.getElementById("deleteConfirmModal"));
  }

  function getActiveFilters() {
    return {
      search: document.getElementById("searchInput").value.trim(),
      category: document.getElementById("filterCategory").value,
      start_date: document.getElementById("filterStartDate").value,
      end_date: document.getElementById("filterEndDate").value,
      sort_by: document.getElementById("sortSelect").value || "date_desc",
    };
  }

  function renderTransactions(items) {
    const tbody = document.getElementById("transactionsTableBody");
    const emptyEl = document.getElementById("transactionsEmptyState");
    const countEl = document.getElementById("filteredCount");
    const totalEl = document.getElementById("filteredTotal");

    tbody.innerHTML = "";
    countEl.textContent = String(items.length);

    const totalAmount = items.reduce((sum, item) => sum + Number(item.amount || 0), 0);
    totalEl.textContent = window.SpendWiseUI.formatINR(totalAmount);

    if (items.length === 0) {
      emptyEl.classList.remove("hidden");
      return;
    }

    emptyEl.classList.add("hidden");

    items.forEach((tx) => {
      const tr = document.createElement("tr");

      const titleTd = document.createElement("td");
      const titleDiv = document.createElement("div");
      titleDiv.className = "tx-title";
      titleDiv.textContent = tx.title;
      titleTd.appendChild(titleDiv);
      if (tx.description) {
        const descDiv = document.createElement("div");
        descDiv.className = "tx-desc";
        descDiv.textContent = tx.description;
        titleTd.appendChild(descDiv);
      }

      const categoryTd = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = "badge badge-indigo";
      badge.textContent = tx.category;
      categoryTd.appendChild(badge);

      const dateTd = document.createElement("td");
      dateTd.textContent = window.SpendWiseUI.formatDateDisplay(tx.expense_date);

      const amountTd = document.createElement("td");
      amountTd.className = "text-right amount-cell tabular-nums";
      amountTd.textContent = window.SpendWiseUI.formatINR(tx.amount);

      const actionsTd = document.createElement("td");
      actionsTd.className = "text-right";
      const actionsWrap = document.createElement("div");
      actionsWrap.className = "row-actions";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-secondary btn-sm";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", () => openEditModal(tx));

      const deleteBtn = document.createElement("button");
      deleteBtn.type = "button";
      deleteBtn.className = "btn btn-danger-outline btn-sm";
      deleteBtn.textContent = "Delete";
      deleteBtn.addEventListener("click", () => openDeleteModal(tx));

      actionsWrap.append(editBtn, deleteBtn);
      actionsTd.appendChild(actionsWrap);

      tr.append(titleTd, categoryTd, dateTd, amountTd, actionsTd);
      tbody.appendChild(tr);
    });
  }

  async function loadTransactions() {
    const filters = getActiveFilters();
    if (filters.start_date && filters.end_date && filters.start_date > filters.end_date) {
      window.SpendWiseUI.showToast(
        "From Date cannot be later than To Date.",
        "warning"
      );
      return;
    }

    try {
      const items = await window.SpendWiseAPI.getExpenses(filters);
      currentTransactions = Array.isArray(items) ? items : [];
      renderTransactions(currentTransactions);
    } catch (err) {
      if (err.status !== 401) {
        window.SpendWiseUI.showToast(
          err.message || "Failed to load transactions.",
          "error"
        );
      }
    }
  }

  function validateTransactionForm() {
    clearFormErrors();

    const title = document.getElementById("txTitle").value.trim();
    const amountRaw = document.getElementById("txAmount").value;
    const amount = Number(amountRaw);
    const expenseDate = document.getElementById("txDate").value;
    const category = document.getElementById("txCategory").value;
    const description = document.getElementById("txDescription").value.trim();

    let valid = true;

    if (!title) {
      setFieldError("txTitle", "txTitleError", "Title is required.");
      valid = false;
    }

    if (!amountRaw || !Number.isFinite(amount) || amount <= 0) {
      setFieldError("txAmount", "txAmountError", "Enter an amount greater than ₹0.");
      valid = false;
    } else if (amount > 10000000) {
      setFieldError("txAmount", "txAmountError", "Amount exceeds maximum allowed limit.");
      valid = false;
    }

    if (!expenseDate) {
      setFieldError("txDate", "txDateError", "Please select a valid date.");
      valid = false;
    }

    if (!category) {
      setFieldError("txCategory", "txCategoryError", "Please choose a category.");
      valid = false;
    }

    if (!valid) return null;

    return {
      title,
      amount: Number(amount.toFixed(2)),
      category,
      expense_date: expenseDate,
      description,
    };
  }

  function initEvents() {
    const addBtn = document.getElementById("openAddTransactionBtn");
    if (addBtn) {
      addBtn.addEventListener("click", openAddModal);
    }

    // Empty-state "Add Transaction" button also resets modal cleanly
    const emptyAddBtn = document.querySelector("#transactionsEmptyState [data-open-dialog]");
    if (emptyAddBtn) {
      emptyAddBtn.addEventListener("click", openAddModal);
    }

    const form = document.getElementById("transactionForm");
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const payload = validateTransactionForm();
      if (!payload) return;

      const editingId = document.getElementById("transactionId").value;
      const saveBtn = document.getElementById("saveTransactionBtn");
      const originalText = saveBtn.textContent;
      saveBtn.disabled = true;
      saveBtn.textContent = "Saving...";

      try {
        if (editingId) {
          await window.SpendWiseAPI.updateExpense(editingId, payload);
          window.SpendWiseUI.showToast("Transaction updated.", "success");
        } else {
          await window.SpendWiseAPI.createExpense(payload);
          window.SpendWiseUI.showToast("Transaction added.", "success");
        }
        window.SpendWiseUI.closeDialog(document.getElementById("transactionModal"));
        await loadTransactions();
      } catch (err) {
        setFormAlert(err.message || "Could not save transaction.");
      } finally {
        saveBtn.disabled = false;
        saveBtn.textContent = originalText;
      }
    });

    const confirmDeleteBtn = document.getElementById("confirmDeleteBtn");
    confirmDeleteBtn.addEventListener("click", async () => {
      if (!pendingDeleteId) return;
      confirmDeleteBtn.disabled = true;
      try {
        await window.SpendWiseAPI.deleteExpense(pendingDeleteId);
        pendingDeleteId = null;
        window.SpendWiseUI.closeDialog(document.getElementById("deleteConfirmModal"));
        window.SpendWiseUI.showToast("Transaction deleted.", "success");
        await loadTransactions();
      } catch (err) {
        window.SpendWiseUI.showToast(
          err.message || "Failed to delete transaction.",
          "error"
        );
      } finally {
        confirmDeleteBtn.disabled = false;
      }
    });

    document.getElementById("searchInput").addEventListener("input", () => {
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(loadTransactions, 250);
    });

    ["filterCategory", "filterStartDate", "filterEndDate", "sortSelect"].forEach((id) => {
      document.getElementById(id).addEventListener("change", loadTransactions);
    });

    document.getElementById("clearFiltersBtn").addEventListener("click", () => {
      document.getElementById("searchInput").value = "";
      document.getElementById("filterCategory").value = "";
      document.getElementById("filterStartDate").value = "";
      document.getElementById("filterEndDate").value = "";
      document.getElementById("sortSelect").value = "date_desc";
      loadTransactions();
    });

    document.getElementById("exportCsvBtn").addEventListener("click", async () => {
      const filters = getActiveFilters();
      try {
        const filename = await window.SpendWiseAPI.exportCsv({
          category: filters.category,
          start_date: filters.start_date,
          end_date: filters.end_date,
        });
        window.SpendWiseUI.showToast(`Downloaded ${filename}`, "success");
      } catch (err) {
        window.SpendWiseUI.showToast(
          err.message || "Failed to export CSV.",
          "error"
        );
      }
    });
  }

  document.addEventListener("DOMContentLoaded", async () => {
    if (!document.getElementById("transactionsTableBody")) return;
    const user = await window.SpendWiseAuth.ready;
    if (!user) return;

    initEvents();
    await loadTransactions();

    if (window.location.hash === "#add") {
      openAddModal();
    }
  });
})();
