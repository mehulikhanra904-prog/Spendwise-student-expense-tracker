/* SpendWise - Authentication Forms, Route Guards & Sidebar Profile */

(function () {
  "use strict";

  const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  function setAlert(el, message, type = "error") {
    if (!el) return;
    if (!message) {
      el.textContent = "";
      el.classList.add("hidden");
      return;
    }
    el.className = `form-alert form-alert-${type}`;
    el.textContent = message;
  }

  function setFieldError(inputEl, errorEl, message) {
    if (errorEl) errorEl.textContent = message || "";
    if (inputEl) {
      inputEl.classList.toggle("is-invalid", Boolean(message));
      inputEl.setAttribute("aria-invalid", message ? "true" : "false");
    }
  }

  function computeInitials(name) {
    if (!name || !name.trim()) return "SW";
    const parts = name.trim().split(/\s+/).filter(Boolean);
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  }

  function populateUserProfile(user) {
    if (!user) return;
    const nameEl = document.getElementById("userName");
    const emailEl = document.getElementById("userEmail");
    const avatarEl = document.getElementById("userAvatar");
    if (nameEl) nameEl.textContent = user.name || "Student Account";
    if (emailEl) emailEl.textContent = user.email || "";
    if (avatarEl) avatarEl.textContent = computeInitials(user.name);
  }

  function initRegisterForm() {
    const form = document.getElementById("registerForm");
    if (!form) return;

    if (window.SpendWiseAPI.getToken()) {
      window.location.replace("dashboard.html");
      return;
    }

    const alertEl = document.getElementById("registerAlert");
    const submitBtn = document.getElementById("registerSubmitBtn");
    const nameInput = document.getElementById("fullName");
    const emailInput = document.getElementById("registerEmail");
    const passwordInput = document.getElementById("registerPassword");
    const confirmInput = document.getElementById("confirmPassword");

    const nameError = document.getElementById("nameError");
    const emailError = document.getElementById("emailError");
    const passwordError = document.getElementById("passwordError");
    const confirmError = document.getElementById("confirmPasswordError");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      setAlert(alertEl, "");

      const name = nameInput.value.trim();
      const email = emailInput.value.trim().toLowerCase();
      const password = passwordInput.value;
      const confirm = confirmInput.value;

      let valid = true;

      if (name.length < 2) {
        setFieldError(nameInput, nameError, "Full name must be at least 2 characters.");
        valid = false;
      } else {
        setFieldError(nameInput, nameError, "");
      }

      if (!EMAIL_REGEX.test(email)) {
        setFieldError(emailInput, emailError, "Please enter a valid email address.");
        valid = false;
      } else {
        setFieldError(emailInput, emailError, "");
      }

      if (password.length < 8) {
        setFieldError(passwordInput, passwordError, "Password must be at least 8 characters long.");
        valid = false;
      } else if (!/[a-zA-Z]/.test(password) || !/\d/.test(password)) {
        setFieldError(passwordInput, passwordError, "Include at least one letter and one number.");
        valid = false;
      } else {
        setFieldError(passwordInput, passwordError, "");
      }

      if (confirm !== password) {
        setFieldError(confirmInput, confirmError, "Passwords do not match.");
        valid = false;
      } else {
        setFieldError(confirmInput, confirmError, "");
      }

      if (!valid) return;

      const originalText = submitBtn.textContent;
      submitBtn.disabled = true;
      submitBtn.textContent = "Creating account...";

      try {
        const result = await window.SpendWiseAPI.register({ name, email, password });
        window.SpendWiseAPI.setSession(result.access_token, result.user);
        window.location.href = "dashboard.html";
      } catch (err) {
        setAlert(alertEl, err.message || "Registration failed. Please try again.");
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
      }
    });
  }

  function initLoginForm() {
    const form = document.getElementById("loginForm");
    if (!form) return;

    if (window.SpendWiseAPI.getToken()) {
      window.location.replace("dashboard.html");
      return;
    }

    const alertEl = document.getElementById("loginAlert");
    const submitBtn = document.getElementById("loginSubmitBtn");
    const emailInput = document.getElementById("loginEmail");
    const passwordInput = document.getElementById("loginPassword");
    const emailError = document.getElementById("loginEmailError");
    const passwordError = document.getElementById("loginPasswordError");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      setAlert(alertEl, "");

      const email = emailInput.value.trim().toLowerCase();
      const password = passwordInput.value;

      let valid = true;

      if (!EMAIL_REGEX.test(email)) {
        setFieldError(emailInput, emailError, "Please enter a valid email address.");
        valid = false;
      } else {
        setFieldError(emailInput, emailError, "");
      }

      if (!password) {
        setFieldError(passwordInput, passwordError, "Please enter your password.");
        valid = false;
      } else {
        setFieldError(passwordInput, passwordError, "");
      }

      if (!valid) return;

      const originalText = submitBtn.textContent;
      submitBtn.disabled = true;
      submitBtn.textContent = "Signing in...";

      try {
        const result = await window.SpendWiseAPI.login({ email, password });
        window.SpendWiseAPI.setSession(result.access_token, result.user);
        window.location.href = "dashboard.html";
      } catch (err) {
        setAlert(alertEl, err.message || "Invalid email or password.");
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
      }
    });
  }

  function initProtectedShell() {
    const logoutBtn = document.getElementById("logoutBtn");
    if (!logoutBtn) return Promise.resolve(null);

    logoutBtn.addEventListener("click", () => {
      window.SpendWiseAPI.clearSession();
      window.location.href = "login.html";
    });

    const sidebarExportBtn = document.getElementById("sidebarExportCsvBtn");
    if (sidebarExportBtn) {
      sidebarExportBtn.addEventListener("click", async () => {
        try {
          const filename = await window.SpendWiseAPI.exportCsv();
          window.SpendWiseUI.showToast(`Downloaded ${filename}`, "success");
        } catch (err) {
          window.SpendWiseUI.showToast(err.message || "CSV export failed.", "error");
        }
      });
    }

    const token = window.SpendWiseAPI.getToken();
    if (!token) {
      window.location.replace("login.html");
      return Promise.resolve(null);
    }

    const cachedUser = window.SpendWiseAPI.getStoredUser();
    if (cachedUser) {
      populateUserProfile(cachedUser);
    }

    return window.SpendWiseAPI.me()
      .then((user) => {
        window.SpendWiseAPI.setSession(token, user);
        populateUserProfile(user);
        return user;
      })
      .catch((err) => {
        if (err.status !== 401) {
          window.SpendWiseUI.showToast(
            err.message || "Unable to verify session.",
            "error"
          );
        }
        return null;
      });
  }

  let resolveReady;
  const readyPromise = new Promise((resolve) => {
    resolveReady = resolve;
  });

  window.SpendWiseAuth = {
    ready: readyPromise,
    populateUserProfile,
  };

  document.addEventListener("DOMContentLoaded", () => {
    initRegisterForm();
    initLoginForm();

    if (document.getElementById("logoutBtn")) {
      initProtectedShell().then((user) => resolveReady(user));
    } else {
      resolveReady(null);
    }
  });
})();
