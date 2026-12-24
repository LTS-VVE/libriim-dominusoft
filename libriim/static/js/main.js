function setupAutosubmit() {
  document.querySelectorAll("[data-autosubmit]").forEach((el) => {
    el.addEventListener("change", () => el.form.requestSubmit());
  });
}

function setupQuantityButtons() {
  document.querySelectorAll(".qty").forEach((box) => {
    const input = box.querySelector("input");
    const max = Number(box.dataset.max);
    box.querySelectorAll("[data-step]").forEach((button) => {
      button.addEventListener("click", () => {
        const next = (Number(input.value) || 0) + Number(button.dataset.step);
        input.value = Math.min(Math.max(next, 1), max);
        input.classList.remove("is-invalid");
      });
    });
  });
}

function setupMobileMenu() {
  const menu = document.getElementById("nav");
  if (!menu) return;
  menu.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      if (menu.classList.contains("show")) bootstrap.Collapse.getOrCreateInstance(menu).hide();
    });
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.classList.contains("show")) {
      bootstrap.Collapse.getOrCreateInstance(menu).hide();
    }
  });
}

function setupFaq() {
  const target = window.location.hash && document.querySelector(".accordion " + window.location.hash);
  if (target && target.classList.contains("accordion-collapse")) {
    bootstrap.Collapse.getOrCreateInstance(target).show();
    target.scrollIntoView({ block: "center" });
  }
}

function formatLek(amount) {
  return amount.toLocaleString("sq-AL", { maximumFractionDigits: 0 }) + " lekë";
}

function updateCartTotals() {
  let subtotal = 0;
  document.querySelectorAll("[data-cart-row]").forEach((row) => {
    const input = row.querySelector("input[name=quantity]");
    const max = Number(input.max) || Infinity;
    const quantity = Math.min(Math.max(Number(input.value) || 0, 0), max);
    const lineTotal = Number(row.dataset.price) * quantity;
    row.querySelector("[data-line-total]").textContent = formatLek(lineTotal);
    subtotal += lineTotal;
  });
  document.querySelectorAll("[data-cart-subtotal]").forEach((el) => {
    el.textContent = formatLek(subtotal);
  });
}

function setupCart() {
  const inputs = document.querySelectorAll("[data-cart-row] input[name=quantity]");
  inputs.forEach((input) => input.addEventListener("input", updateCartTotals));
}

document.addEventListener("DOMContentLoaded", () => {
  setupAutosubmit();
  setupQuantityButtons();
  setupMobileMenu();
  setupFaq();
  setupCart();
});
