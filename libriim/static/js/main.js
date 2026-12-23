// autosubmit on change (sort, cart qty)
document.querySelectorAll("[data-autosubmit]").forEach((el) => {
  el.addEventListener("change", () => el.form.requestSubmit());
});

// +/- buttons on book page, clamp to stock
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

// cart preview: update line and cart totals while typing, server recalculates on submit
function cartNumber(text) { return Number(text.replace(/[^\d]/g, "")) || 0; }
function lek(n) { return n.toLocaleString("sq-AL") + " lekë"; }
function updateCart() {
  let subtotal = 0;
  document.querySelectorAll("table tbody tr").forEach((row) => {
    const input = row.querySelector(".qty-small");
    const cells = row.querySelectorAll("td");
    if (!input || cells.length < 4) return;
    const line = cartNumber(cells[1].textContent) * (Number(input.value) || 0);
    cells[3].textContent = lek(line);
    subtotal += line;
  });
  document.querySelectorAll(".col-lg-4 .d-flex span:last-child").forEach((span, i) => {
    if (i !== 1) span.textContent = lek(subtotal);
  });
}
document.querySelectorAll(".qty-small").forEach((el) => el.addEventListener("input", updateCart));
