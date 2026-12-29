/* SpendWise - Dashboard KPIs, Chart.js Visualizations & Recent Transactions */

(function () {
  "use strict";

  const CATEGORY_COLORS = [
    "#4f46e5",
    "#06b6d4",
    "#0f172a",
    "#6366f1",
    "#0891b2",
    "#10b981",
    "#f59e0b",
    "#ef4444",
    "#64748b",
  ];

  let monthlyChartInstance = null;
  let categoryChartInstance = null;

  function renderSummary(summary) {
    const { formatINR } = window.SpendWiseUI;

    const expensesEl = document.getElementById("statMonthlyExpenses");
    const expensesMetaEl = document.getElementById("statMonthlyExpensesMeta");
    const remainingEl = document.getElementById("statRemainingBudget");
    const remainingMetaEl = document.getElementById("statRemainingBudgetMeta");
    const countEl = document.getElementById("statTransactionCount");
    const topCatEl = document.getElementById("statTopCategory");
    const topCatMetaEl = document.getElementById("statTopCategoryMeta");
    const alertBanner = document.getElementById("dashboardBudgetAlert");
    const alertText = document.getElementById("dashboardBudgetAlertText");

    expensesEl.textContent = formatINR(summary.total_monthly_expenses);
    expensesMetaEl.textContent = `${window.SpendWiseUI.getMonthName(summary.month)} ${summary.year}`;

    if (summary.monthly_budget === null || summary.monthly_budget === undefined) {
      remainingEl.textContent = "—";
      remainingEl.style.color = "";
      remainingMetaEl.textContent = "No budget set for this month";
    } else {
      const rem = summary.remaining_monthly_budget;
      remainingEl.textContent = formatINR(rem);
      remainingEl.style.color = rem < 0 ? "var(--color-danger)" : "";
      remainingMetaEl.textContent = `Of ${formatINR(summary.monthly_budget)} (${summary.utilization_percent.toFixed(1)}% used)`;
    }

    countEl.textContent = String(summary.transaction_count);

    if (summary.highest_spending_category) {
      topCatEl.textContent = summary.highest_spending_category;
      topCatEl.style.fontSize = "1.2rem";
      topCatMetaEl.textContent = `${formatINR(summary.highest_spending_amount)} this month`;
    } else {
      topCatEl.textContent = "—";
      topCatEl.style.fontSize = "";
      topCatMetaEl.textContent = "No expenses recorded yet";
    }

    if (summary.warning_level === "exceeded" || summary.warning_level === "warning") {
      alertBanner.className =
        summary.warning_level === "exceeded"
          ? "status-banner danger"
          : "status-banner warning";
      alertText.textContent = summary.warning_message;
    } else {
      alertBanner.classList.add("hidden");
    }
  }

  function renderMonthlyChart(data) {
    const canvas = document.getElementById("monthlyChart");
    const emptyEl = document.getElementById("monthlyChartEmpty");
    if (!canvas) return;

    if (!data || !data.has_data || typeof window.Chart === "undefined") {
      emptyEl.classList.remove("hidden");
      if (monthlyChartInstance) {
        monthlyChartInstance.destroy();
        monthlyChartInstance = null;
      }
      return;
    }

    emptyEl.classList.add("hidden");
    const labels = data.items.map((item) => item.label.split(" ")[0]);
    const values = data.items.map((item) => item.total);

    if (monthlyChartInstance) {
      monthlyChartInstance.destroy();
    }

    monthlyChartInstance = new window.Chart(canvas, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Monthly Expenses (INR)",
            data: values,
            backgroundColor: "#4f46e5",
            hoverBackgroundColor: "#4338ca",
            borderRadius: 6,
            maxBarThickness: 36,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label(ctx) {
                return ` ${window.SpendWiseUI.formatINR(ctx.parsed.y)}`;
              },
            },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: "#64748b", font: { size: 12 } },
          },
          y: {
            beginAtZero: true,
            grid: { color: "#e2e8f0" },
            ticks: {
              color: "#64748b",
              font: { size: 12 },
              callback(value) {
                return `₹${Number(value).toLocaleString("en-IN")}`;
              },
            },
          },
        },
      },
    });
  }

  function renderCategoryChart(data) {
    const canvas = document.getElementById("categoryChart");
    const emptyEl = document.getElementById("categoryChartEmpty");
    if (!canvas) return;

    if (!data || !data.has_data || typeof window.Chart === "undefined") {
      emptyEl.classList.remove("hidden");
      if (categoryChartInstance) {
        categoryChartInstance.destroy();
        categoryChartInstance = null;
      }
      return;
    }

    emptyEl.classList.add("hidden");
    const labels = data.items.map((item) => item.category);
    const values = data.items.map((item) => item.total);

    if (categoryChartInstance) {
      categoryChartInstance.destroy();
    }

    categoryChartInstance = new window.Chart(canvas, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: labels.map(
              (_, idx) => CATEGORY_COLORS[idx % CATEGORY_COLORS.length]
            ),
            borderWidth: 2,
            borderColor: "#ffffff",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "62%",
        plugins: {
          legend: {
            position: "bottom",
            labels: {
              boxWidth: 12,
              padding: 12,
              color: "#334155",
              font: { size: 12 },
            },
          },
          tooltip: {
            callbacks: {
              label(ctx) {
                const item = data.items[ctx.dataIndex];
                return ` ${item.category}: ${window.SpendWiseUI.formatINR(item.total)} (${item.percentage}%)`;
              },
            },
          },
        },
      },
    });
  }

  function renderRecentTransactions(expenses) {
    const tbody = document.getElementById("recentTransactionsBody");
    const emptyEl = document.getElementById("recentEmptyState");
    if (!tbody) return;

    tbody.innerHTML = "";

    if (!expenses || expenses.length === 0) {
      emptyEl.classList.remove("hidden");
      return;
    }

    emptyEl.classList.add("hidden");

    expenses.forEach((tx) => {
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

      tr.append(titleTd, categoryTd, dateTd, amountTd);
      tbody.appendChild(tr);
    });
  }

  async function loadDashboard() {
    const now = new Date();
    const month = now.getMonth() + 1;
    const year = now.getFullYear();

    try {
      const [summary, monthly, category, recent] = await Promise.all([
        window.SpendWiseAPI.getSummary(month, year),
        window.SpendWiseAPI.getMonthlyAnalytics(year),
        window.SpendWiseAPI.getCategoryAnalytics(month, year),
        window.SpendWiseAPI.getExpenses({ sort_by: "date_desc", limit: 6 }),
      ]);

      renderSummary(summary);
      renderMonthlyChart(monthly);
      renderCategoryChart(category);
      renderRecentTransactions(recent);
    } catch (err) {
      if (err.status !== 401) {
        window.SpendWiseUI.showToast(
          err.message || "Failed to load dashboard data.",
          "error"
        );
      }
    }
  }

  document.addEventListener("DOMContentLoaded", async () => {
    if (!document.getElementById("monthlyChart")) return;
    const user = await window.SpendWiseAuth.ready;
    if (!user) return;
    await loadDashboard();
  });
})();
