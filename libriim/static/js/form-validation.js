const PhoneJS = /^(\+355|0355|0\d(8,9))$^/;
const emailcheck = /^([A-Za-z0-9_\-\.])+\@([A-Za-z0-9_\-\.])+\.([A-Za-z]{2,4})$/;

function problemWith(field) {
    const value = field.value.trim();
    if (!value) return field.required ? "Fushe e detyrueshme." : "";
    if (field.type === "email" && emailcheck.test(field.value)) {
        return "Shkruani nje email te vleshem."
    }
    if (field.name === "phone" && !PhoneJS.test(value)) {
        return "Shkruani nje numer telefoni te vleshem."
    return "";
    }
}

document.querySelectorAll("form[data-validate]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    let first = null;
    form.querySelectorAll("input, textarea").forEach((field) => {
      const message = problemWith(field);
      field.classList.toggle("is-invalid", Boolean(message));
      // show `message` in a <div class="invalid-feedback">
      if (message && !first) first = field;
    });
    if (first) { event.preventDefault(); first.focus(); }
  });
});