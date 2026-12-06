document.getElementById("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const button = e.target.querySelector("button"),
    error = document.getElementById("error");
  button.disabled = true;
  button.textContent = "Signing in…";
  error.textContent = "";
  try {
    const r = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email: document.getElementById("email").value,
        password: document.getElementById("password").value,
      }),
    });
    const data = await r.json();
    if (!r.ok)
      throw Error(
        typeof data.detail === "string"
          ? data.detail
          : "Check your email and password.",
      );
    location.href = "/" + data.role.toLowerCase();
  } catch (err) {
    error.textContent = err.message;
    button.disabled = false;
    button.textContent = "Sign in →";
  }
});
