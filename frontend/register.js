document.addEventListener("DOMContentLoaded", () => {
    const registerbtn = document.getElementById("registerbtn");
    const message = document.getElementById("registermessage");
    if (!registerbtn) return;
    registerbtn.addEventListener("click", async () => {
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const password2 = document.getElementById("password2").value;

        const title = document.getElementById("title").value.trim();
        const loc = document.getElementById("location").value.trim();
        const remote = document.getElementById("remote")?.checked? "true":"false";
        message.textContent = "";
        if (!email || !password || !password2) {
            message.textContent = "All fields are required.";
            return;
        }
        if (password !== password2) {
            message.textContent = "Passwords do not match.";
            return;
        }
        message.textContent = "Creating account";

        try {
            const response = await fetch("/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email,
                     password,
                     default_title:title||null,
                     default_location:loc||null,
                     remote_pref:remote
                    })
                     });

            const result = await response.json().catch(() => null);

            if (response.ok) {
                message.textContent = "Account created! Redirecting...";
                setTimeout(()=>{
                    window.location.href = "/login.html";
                },800);
            } else {
                const errorMsg = result?.detail|| result?.message||"Registration failed.";
                message.textContent = errorMsg;
                    }
        } catch (err) {
            console.error(err);
            message.textContent= "Something went wrong.";
        }
    });

    const loginLink = document.getElementById("loginLink");
    if (loginLink){
        loginLink.addEventListener("click", () => {
        window.location.href = "/login.html";
    });
    }
});
