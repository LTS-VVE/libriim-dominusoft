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
