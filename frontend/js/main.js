/* SpendWise - Shared UI Helpers & Navigation Controls */

(function () {
  "use strict";

  const MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ];

  function formatINR(amount) {
    const num = Number(amount);
    if (!Number.isFinite(num)) return "₹0.00";
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(num);
  }

  function formatDateDisplay(isoDate) {
    if (!isoDate) return "—";
    const parts = String(isoDate).split("-");
    if (parts.length !== 3) return isoDate;
    const date = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    if (Number.isNaN(date.getTime())) return isoDate;
    return date.toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric"
    });
  }

  function getMonthName(monthNumber) {
    return MONTH_NAMES[Number(monthNumber) - 1] || "";
  }

  function showToast(message, type = "info") {
    let container = document.getElementById("toastContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "toastContainer";
      container.className = "toast-container";
      container.setAttribute("role", "status");
      container.setAttribute("aria-live", "polite");
      document.body.appendChild(container);
    }

    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    window.setTimeout(() => {
      toast.remove();
    }, 3500);
  }

  function openDialog(dialogEl) {
    if (!dialogEl) return;
    if (typeof dialogEl.showModal === "function") {
      if (!dialogEl.open) dialogEl.showModal();
    } else {
      dialogEl.setAttribute("open", "");
    }
  }

  function closeDialog(dialogEl) {
    if (!dialogEl) return;
    if (typeof dialogEl.close === "function" && dialogEl.open) {
      dialogEl.close();
    } else {
      dialogEl.removeAttribute("open");
    }
  }

  function initLandingNav() {
    const toggle = document.getElementById("mobileNavToggle");
    const panel = document.getElementById("mobileNavPanel");
    if (!toggle || !panel) return;

    toggle.addEventListener("click", () => {
      const isOpen = panel.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(isOpen));
    });

    panel.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        panel.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  function initSidebar() {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const openBtn = document.getElementById("menuToggle");
    const closeBtn = document.getElementById("sidebarClose");
    if (!sidebar) return;

    const setOpen = (isOpen) => {
      sidebar.classList.toggle("open", isOpen);
      if (overlay) overlay.classList.toggle("open", isOpen);
      if (openBtn) openBtn.setAttribute("aria-expanded", String(isOpen));
    };

    if (openBtn) openBtn.addEventListener("click", () => setOpen(true));
    if (closeBtn) closeBtn.addEventListener("click", () => setOpen(false));
    if (overlay) overlay.addEventListener("click", () => setOpen(false));

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && sidebar.classList.contains("open")) {
        setOpen(false);
      }
    });
  }

  function initPasswordToggles() {
    document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetId = btn.getAttribute("data-toggle-password");
        const input = document.getElementById(targetId);
        if (!input) return;

        const showing = input.type === "text";
        input.type = showing ? "password" : "text";
        btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
        btn.setAttribute("aria-pressed", String(!showing));

        const eyeOpen = btn.querySelector(".icon-eye");
        const eyeClosed = btn.querySelector(".icon-eye-off");
        if (eyeOpen && eyeClosed) {
          eyeOpen.classList.toggle("hidden", !showing);
          eyeClosed.classList.toggle("hidden", showing);
        }
      });
    });
  }

  function initDialogTriggers() {
    document.querySelectorAll("[data-open-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const dialog = document.getElementById(btn.getAttribute("data-open-dialog"));
        openDialog(dialog);
      });
    });

    document.querySelectorAll("[data-close-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const dialog = btn.closest("dialog");
        closeDialog(dialog);
      });
    });

    document.querySelectorAll("dialog.modal").forEach((dialog) => {
      dialog.addEventListener("click", (event) => {
        if (event.target === dialog) {
          closeDialog(dialog);
        }
      });
    });
  }

  function initCurrentPeriodLabel() {
    const label = document.getElementById("currentPeriodLabel");
    if (!label) return;
    const now = new Date();
    label.textContent = `${MONTH_NAMES[now.getMonth()]} ${now.getFullYear()}`;
  }

  function initFooterYear() {
    document.querySelectorAll("[data-current-year]").forEach((el) => {
      el.textContent = String(new Date().getFullYear());
    });
  }

  window.SpendWiseUI = {
    MONTH_NAMES,
    formatINR,
    formatDateDisplay,
    getMonthName,
    showToast,
    openDialog,
    closeDialog
  };

  document.addEventListener("DOMContentLoaded", () => {
    initLandingNav();
    initSidebar();
    initPasswordToggles();
    initDialogTriggers();
    initCurrentPeriodLabel();
    initFooterYear();
  });
})();
