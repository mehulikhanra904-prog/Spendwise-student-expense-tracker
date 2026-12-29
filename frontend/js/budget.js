/* SpendWise - Monthly Budget Setup, Utilization & Warnings */

(function () {
  "use strict";

  let savedBudgets = [];

  function setAlert(message, type = "error") {
    const el = document.getElementById("budgetFormAlert");
    if (!el) return;
    if (!message) {
      el.textContent = "";
      el.classList.add("hidden");
      return;
    }
    el.className = `form-alert form-alert-${type}`;
    el.textContent = message;
  }

  function setLimitError(message) {
    const input = document.getElementById("monthlyLimit");
    const err = document.getElementById("monthlyLimitError");
    if (err) err.textContent = message || "";
    if (input) {
      input.classList.toggle("is-invalid", Boolean(message));
      input.setAttribute("aria-invalid", message ? "true" : "false");
    }
  }

  function calculateDaysRemaining(month, year) {
    const today = new Date();
    const daysInMonth = new Date(year, month, 0).getDate();
    if (year === today.getFullYear() && month === today.getMonth() + 1) {
      return Math.max(daysInMonth - today.getDate() + 1, 1);
    }
    if (
      year < today.getFullYear() ||
      (year === today.getFullYear() && month < today.getMonth() + 1)
    ) {
      return 0;
    }
    return daysInMonth;
  }

  function renderBudgetOverview(data) {
    const { formatINR, getMonthName } = window.SpendWiseUI;
    const monthName = getMonthName(data.selected_month);
    const periodLabel = `${monthName} ${data.selected_year}`;

    const limitValEl = document.getElementById("budgetLimitValue");
    const periodTextEl = document.getElementById("budgetPeriodText");
    const spentValEl = document.getElementById("budgetSpentValue");
    const remainingValEl = document.getElementById("budgetRemainingValue");
    const remainingMetaEl = document.getElementById("budgetRemainingMeta");
    const statusBanner = document.getElementById("budgetStatusBanner");
    const statusText = document.getElementById("budgetStatusText");
    const utilBadge = document.getElementById("utilizationBadge");
    const utilPct = document.getElementById("utilizationPercent");
    const utilRatio = document.getElementById("utilizationRatio");
    const progressTrack = document.getElementById("budgetProgressTrack");
    const progressFill = document.getElementById("budgetProgressFill");
    const healthText = document.getElementById("budgetHealthText");
    const daysLeftEl = document.getElementById("daysLeftValue");
    const dailySafeEl = document.getElementById("dailySafeSpend");

    spentValEl.textContent = formatINR(data.total_spent);
    const daysLeft = calculateDaysRemaining(data.selected_month, data.selected_year);
    daysLeftEl.textContent = daysLeft > 0 ? `${daysLeft} day(s)` : "Month ended";

    const active = data.active_budget;
    if (!active) {
      limitValEl.textContent = "₹0.00";
      periodTextEl.textContent = `No limit set for ${periodLabel}`;
      remainingValEl.textContent = "—";
      remainingValEl.style.color = "";
      remainingMetaEl.textContent = "Set a budget below to track remaining balance";
      utilPct.textContent = "0%";
      utilRatio.textContent = `${formatINR(data.total_spent)} spent · no limit set`;
      progressFill.style.width = "0%";
      progressFill.className = "progress-fill";
      progressTrack.setAttribute("aria-valuenow", "0");
      utilBadge.className = "badge badge-neutral";
      utilBadge.textContent = "Not Configured";
      healthText.textContent = "Waiting for budget";
      dailySafeEl.textContent = "—";
      statusBanner.classList.add("hidden");
      return;
    }

    limitValEl.textContent = formatINR(active.monthly_limit);
    periodTextEl.textContent = `Active limit for ${periodLabel}`;
    remainingValEl.textContent = formatINR(active.remaining_balance);
    remainingValEl.style.color =
      active.remaining_balance < 0 ? "var(--color-danger)" : "";
    remainingMetaEl.textContent =
      active.remaining_balance < 0 ? "Over budget" : "Available for this month";

    const pct = Number(active.utilization_percent || 0);
    const visualWidth = Math.min(Math.max(pct, 0), 100);
    utilPct.textContent = `${pct.toFixed(1)}%`;
    utilRatio.textContent = `${formatINR(active.total_spent)} of ${formatINR(active.monthly_limit)} used`;
    progressFill.style.width = `${visualWidth}%`;
    progressTrack.setAttribute("aria-valuenow", String(Math.round(visualWidth)));

    if (active.warning_level === "exceeded") {
      progressFill.className = "progress-fill danger";
      utilBadge.className = "badge badge-danger";
      utilBadge.textContent = "Exceeded";
      healthText.textContent = "Over monthly limit";
      statusBanner.className = "status-banner danger";
      statusText.textContent = active.warning_message;
    } else if (active.warning_level === "warning") {
      progressFill.className = "progress-fill warning";
      utilBadge.className = "badge badge-warning";
      utilBadge.textContent = "Approaching Limit";
      healthText.textContent = "80%+ budget used";
      statusBanner.className = "status-banner warning";
      statusText.textContent = active.warning_message;
    } else {
      progressFill.className = "progress-fill safe";
      utilBadge.className = "badge badge-success";
      utilBadge.textContent = "On Track";
      healthText.textContent = "Within safe limit";
      statusBanner.classList.add("hidden");
    }

    if (daysLeft > 0 && active.remaining_balance > 0) {
      dailySafeEl.textContent = formatINR(active.remaining_balance / daysLeft);
    } else if (active.remaining_balance <= 0) {
      dailySafeEl.textContent = "₹0.00";
    } else {
      dailySafeEl.textContent = "—";
    }
  }

  function renderBudgetHistory(items) {
    const tbody = document.getElementById("budgetHistoryBody");
    const emptyEl = document.getElementById("budgetHistoryEmpty");
    tbody.innerHTML = "";

    if (!items || items.length === 0) {
      emptyEl.classList.remove("hidden");
      return;
    }

    emptyEl.classList.add("hidden");

    items.forEach((item) => {
      const tr = document.createElement("tr");

      const monthTd = document.createElement("td");
      monthTd.className = "tx-title";
      monthTd.textContent = `${window.SpendWiseUI.getMonthName(item.month)} ${item.year}`;

      const limitTd = document.createElement("td");
      limitTd.className = "text-right amount-cell tabular-nums";
      limitTd.textContent = window.SpendWiseUI.formatINR(item.monthly_limit);

      const actionTd = document.createElement("td");
      actionTd.className = "text-right";
      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-secondary btn-sm";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", () => {
        setAlert("");
        setLimitError("");
        document.getElementById("editingBudgetId").value = String(item.id);
        document.getElementById("budgetMonth").value = String(item.month);
        document.getElementById("budgetYear").value = String(item.year);
        document.getElementById("monthlyLimit").value = String(item.monthly_limit);
        document.getElementById("saveBudgetBtn").textContent = "Update Monthly Budget";
        document.getElementById("viewMonth").value = String(item.month);
        document.getElementById("viewYear").value = String(item.year);
        loadBudgetOverview();
        document.getElementById("monthlyLimit").focus();
      });

      actionTd.appendChild(editBtn);
      tr.append(monthTd, limitTd, actionTd);
      tbody.appendChild(tr);
    });
  }

  function syncFormMode() {
    const month = Number(document.getElementById("budgetMonth").value);
    const year = Number(document.getElementById("budgetYear").value);
    const existing = savedBudgets.find((b) => b.month === month && b.year === year);

    const editingIdEl = document.getElementById("editingBudgetId");
    const limitInput = document.getElementById("monthlyLimit");
    const saveBtn = document.getElementById("saveBudgetBtn");

    if (existing) {
      editingIdEl.value = String(existing.id);
      limitInput.value = String(existing.monthly_limit);
      saveBtn.textContent = "Update Monthly Budget";
    } else {
      editingIdEl.value = "";
      saveBtn.textContent = "Save Monthly Budget";
    }
  }

  async function loadBudgetOverview() {
    const month = Number(document.getElementById("viewMonth").value);
    const year = Number(document.getElementById("viewYear").value);

    try {
      const data = await window.SpendWiseAPI.getBudget({ month, year });
      savedBudgets = Array.isArray(data.budgets) ? data.budgets : [];
      renderBudgetOverview(data);
      renderBudgetHistory(savedBudgets);
      syncFormMode();
    } catch (err) {
      if (err.status !== 401) {
        window.SpendWiseUI.showToast(
          err.message || "Failed to load budget data.",
          "error"
        );
      }
    }
  }

  function initEvents() {
    document.getElementById("viewMonth").addEventListener("change", () => {
      document.getElementById("budgetMonth").value =
        document.getElementById("viewMonth").value;
      loadBudgetOverview();
    });

    document.getElementById("viewYear").addEventListener("change", () => {
      document.getElementById("budgetYear").value =
        document.getElementById("viewYear").value;
      loadBudgetOverview();
    });

    document.getElementById("budgetMonth").addEventListener("change", syncFormMode);
    document.getElementById("budgetYear").addEventListener("change", syncFormMode);

    document.getElementById("budgetForm").addEventListener("submit", async (event) => {
      event.preventDefault();
      setAlert("");
      setLimitError("");

      const month = Number(document.getElementById("budgetMonth").value);
      const year = Number(document.getElementById("budgetYear").value);
      const limitRaw = document.getElementById("monthlyLimit").value;
      const monthlyLimit = Number(limitRaw);

      if (!limitRaw || !Number.isFinite(monthlyLimit) || monthlyLimit <= 0) {
        setLimitError("Enter a monthly limit greater than ₹0.");
        return;
      }

      const existing = savedBudgets.find((b) => b.month === month && b.year === year);
      const saveBtn = document.getElementById("saveBudgetBtn");
      const originalText = saveBtn.textContent;
      saveBtn.disabled = true;
      saveBtn.textContent = "Saving...";

      try {
        if (existing) {
          await window.SpendWiseAPI.updateBudget(existing.id, {
            monthly_limit: Number(monthlyLimit.toFixed(2)),
          });
          setAlert("Monthly budget updated successfully.", "success");
          window.SpendWiseUI.showToast("Budget updated.", "success");
        } else {
          await window.SpendWiseAPI.createBudget({
            monthly_limit: Number(monthlyLimit.toFixed(2)),
            month,
            year,
          });
          setAlert("Monthly budget saved successfully.", "success");
          window.SpendWiseUI.showToast("Budget saved.", "success");
        }

        document.getElementById("viewMonth").value = String(month);
        document.getElementById("viewYear").value = String(year);
        await loadBudgetOverview();
      } catch (err) {
        setAlert(err.message || "Could not save budget.", "error");
      } finally {
        saveBtn.disabled = false;
        saveBtn.textContent = existing ? "Update Monthly Budget" : originalText;
      }
    });
  }

  document.addEventListener("DOMContentLoaded", async () => {
    if (!document.getElementById("budgetForm")) return;
    const user = await window.SpendWiseAuth.ready;
    if (!user) return;

    const now = new Date();
    const currentMonth = String(now.getMonth() + 1);
    const currentYear = String(now.getFullYear());

    document.getElementById("viewMonth").value = currentMonth;
    document.getElementById("viewYear").value = currentYear;
    document.getElementById("budgetMonth").value = currentMonth;
    document.getElementById("budgetYear").value = currentYear;

    initEvents();
    await loadBudgetOverview();
  });
})();
