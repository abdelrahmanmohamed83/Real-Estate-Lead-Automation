const form = document.querySelector("#lead-form");
const successCard = document.querySelector("#success-card");
const errorMessage = document.querySelector("#form-error");
const submitButton = form.querySelector("button[type='submit']");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorMessage.textContent = "";

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const payload = Object.fromEntries(new FormData(form));
  payload.name = payload.name.trim();
  payload.phone = payload.phone.trim();
  payload.message = payload.message.trim();
  payload.email = payload.email.trim() || null;

  submitButton.disabled = true;
  submitButton.querySelector("span").textContent = "Finding your match…";

  try {
    const response = await fetch("/leads", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const result = await response.json();

    if (!response.ok) {
      const detail = Array.isArray(result.detail)
        ? result.detail[0]?.msg
        : result.detail;
      throw new Error(detail || "We could not send your request. Please try again.");
    }

    form.hidden = true;
    successCard.hidden = false;
  } catch (error) {
    errorMessage.textContent = error.message || "Something went wrong. Please try again.";
  } finally {
    submitButton.disabled = false;
    submitButton.querySelector("span").textContent = "Find my perfect home";
  }
});

document.querySelector("#send-another").addEventListener("click", () => {
  form.reset();
  successCard.hidden = true;
  form.hidden = false;
  form.querySelector("input[name='name']").focus();
});
