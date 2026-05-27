document.addEventListener("DOMContentLoaded",()=>{
    const loginbtn= document.getElementById("loginbtn");
    const registerbtn= document.getElementById("registerBtn");
    const message= document.getElementById("loginmessage");

    if (!loginbtn) return;
    loginbtn.addEventListener("click", async ()=>{
        const email= document.getElementById("email").value.trim();
        const password= document.getElementById("password").value;
        if (!email || !password) {
            message.textContent= "Please enter both email and password.";
            return;
        }
        message.textContent= "Logging in...";
        try {
            const response= await fetch("/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"},
                body: JSON.stringify({email, password})});
            const result= await response.json().catch(()=>null);
            if (response.ok && result && result.user) {
                message.textContent= "Login successful! Redirecting...";
                window.location.href= "/index.html";
            } else {
                const errorMsg= result?.detail || result?.message || "Login failed. try again.";
                message.textContent= errorMsg;
            }
        } catch (error) {
            console.error("Error during login:", error);
            message.textContent= "An error occurred. try again later.";
        }
    });

    if (registerbtn) {
        registerbtn.addEventListener("click", ()=>{
            window.location.href= "/register.html";
        });
    }
});