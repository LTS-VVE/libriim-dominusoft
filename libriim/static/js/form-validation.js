// client side checks, server validates again anyway
const MESSAGES = {
  required: "Kjo fushë është e detyrueshme.",
  email: "Shkruani një email të vlefshëm.",
  phone: "Shkruani një numër telefoni të vlefshëm.",
  minlength: (n) => `Duhet të ketë të paktën ${n} karaktere.`,
};
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
// albanian phone formats: 06x, 04, +355
const PHONE = /^(\+355|00355|0)\d{8,9}$/;

function problemWith(field) {
  const value = field.value.trim();
  if (!value) return field.required ? MESSAGES.required : "";
  if (field.type === "email" && !EMAIL.test(value)) return MESSAGES.email;
  if ("phone" in field.dataset && !PHONE.test(value.replace(/[\s().\-/]/g, ""))) {
    return MESSAGES.phone;
  }
  const min = Number(field.getAttribute("minlength"));
  if (min && value.length < min) return field.dataset.minMessage || MESSAGES.minlength(min);
  return "";
}

function showProblem(field, message) {
  const wrap = field.parentElement;
  // clear old server error once user types
  wrap.querySelectorAll(".invalid-feedback:not(.js-feedback)").forEach((el) => el.remove());

  let box = wrap.querySelector(".js-feedback");
  if (!box) {
    box = document.createElement("div");
    box.className = "invalid-feedback js-feedback";
    box.id = `${field.id}-error`;
    field.after(box);
  }
  box.textContent = message;
  field.classList.toggle("is-invalid", Boolean(message));
  if (message) {
    field.setAttribute("aria-invalid", "true");
    field.setAttribute("aria-describedby", box.id);
  } else {
    field.removeAttribute("aria-invalid");
    field.removeAttribute("aria-describedby");
  }
}

function check(field) {
  const message = problemWith(field);
  showProblem(field, message);
  return !message;
}

document.querySelectorAll("form[data-validate]").forEach((form) => {
  const fields = [...form.querySelectorAll("input, textarea, select")].filter(
    (f) => f.type !== "hidden" && f.type !== "radio" && !f.closest(".honeypot")
  );

  fields.forEach((field) => {
    field.addEventListener("blur", () => {
      if (field.value.trim() || field.classList.contains("is-invalid")) check(field);
    });
    field.addEventListener("input", () => {
      if (field.classList.contains("is-invalid")) check(field);
    });
  });

  form.addEventListener("submit", (event) => {
    const bad = fields.filter((field) => !check(field));
    if (bad.length) {
      event.preventDefault();
      bad[0].focus();
      return;
    }
    // prevent double submit
    form.querySelectorAll("button:not([type=button])").forEach((button) => {
      button.disabled = true;
    });
  });
});
