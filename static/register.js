document.getElementById("registerForm").addEventListener("submit", async function(event) {
    event.preventDefault();

   const response = await fetch("/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            username: document.getElementById("username").value,
            password: document.getElementById("password").value
        })
    });

    if (response.ok) {
       window.location.href = "/login";
    } else {
        alert("Registration failed");
    }
});