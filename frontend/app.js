const API_BASE_URL = ""; 

const ENDPOINTS = {
    login: "/login",
    signup: "/register",
    profile: "/profile",
    match: "/match",
    jobs: "/jobs"
};

const state = {
    currentUser: null
};

async function apiJson(path, options = {}) {
    const headers = { "Content-Type": "application/json", ...options.headers };
    const res = await fetch(API_BASE_URL + path, { ...options, headers });
    let data = null;
    try { data = await res.json(); } catch(e) {}

    if (!res.ok) {
        const msg = data?.detail || data?.message || "Request failed";
        throw new Error(msg);
    }
    return data;
}

// --- NAVIGATION ---
function navigateTo(viewName) {
    document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
    const target = document.getElementById(`view-${viewName}`);
    if (target) target.classList.add('active');
    
    togglesSidebar(false);
    
    // Auth Guard
    if(viewName === 'profile' || viewName === 'myjobs') {
        if(!state.currentUser) {
            alert("Please login first");
            navigateTo('login');
            return;
        }
    }

    if (viewName === 'home') loadAllJobs();
    if (viewName === 'profile') loadProfileData();
    if (viewName === 'myjobs') loadMyJobsData();
    
    updateAuthUI();
}

function updateAuthUI() {
    const isLoggedIn = !!state.currentUser;
    const loginside = document.getElementById("loginside");
    const logoutside = document.getElementById("logoutside");
    if(loginside) loginside.style.display = isLoggedIn ? "none" : "block";
    if(logoutside) logoutside.style.display = isLoggedIn ? "block" : "none";
}

// --- SIDEBAR ---
function togglesSidebar(open) {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("overlay");
    if (show){
        sidebar.classList.add("open");
        overlay.classList.add("show");
        sidebar.style.display="block";
        overlay.style.display="block";
    } else {
        sidebar.classList.remove("open");
        overlay.classList.remove("show");
        }
}
// --- AUTH ---
async function handleLogin() {
    const email = document.getElementById("login-email").value.trim();
    const password = document.getElementById("login-password").value;
    const message = document.getElementById("loginmessage");

    message.textContent = "Logging in...";
    try {
        const data = await apiJson(ENDPOINTS.login, {
            method: "POST",
            body: JSON.stringify({ email, password })
        });
        state.currentUser = data.user;
        message.textContent = "Success!";
        setTimeout(() => navigateTo("home"), 500);
    } catch (err) {
        message.textContent = err.message;
    }
}

async function handleRegister() {
    const email = document.getElementById("reg-email").value;
    const password = document.getElementById("reg-password").value;
    const title = document.getElementById("reg-title").value;
    const loc = document.getElementById("reg-location").value;
    const remote = document.getElementById("reg-remote").checked ? "true" : "false"; 
    const message = document.getElementById("registermessage");

    try {
        await apiJson(ENDPOINTS.signup, {
            method: "POST",
            body: JSON.stringify({ 
                email, password, 
                default_title: title, 
                default_location: loc,
                remote_pref: remote
            })
        });
        message.textContent = "Account created! Please login.";
        setTimeout(() => navigateTo("login"), 1000);
    } catch (err) {
        message.textContent = err.message;
    }
}

// --- JOBS ---
async function loadAllJobs() {
    const container = document.getElementById("jobs");
    try {
        const data = await apiJson(ENDPOINTS.jobs);
        if(!data.jobs || data.jobs.length === 0) {
            container.innerHTML = "<p>No jobs found in S3 bucket.</p>";
            return;
        }
        container.innerHTML = data.jobs.map(j => `
            <div class="job-card">
                <p><strong>${j.title || j.job_title}</strong> at ${j.company_name || "Unknown"}</p>
                <p>${j.location || ""}</p>
                ${j.apply_url ? `<a href="${j.apply_url}" target="_blank" style="color:blueviolet;">Apply</a>` : ""}
            </div>`).join('');
    } catch (e) {
        container.innerHTML = "<p>Error loading jobs.</p>";
    }
}

// --- PROFILE ---
async function loadProfileData() {
    if (!state.currentUser) return;
    const u = state.currentUser;
    document.getElementById("profile-info").innerHTML = `<p><strong>Email:</strong> ${u.email}</p>`;
    
    try {
        const data = await apiJson(`${ENDPOINTS.profile}?email=${u.email}`);
        if(data.user) {
            document.getElementById("profile-title").value = data.user.default_title || "";
            document.getElementById("profile-location").value = data.user.default_location || "";
            document.getElementById("profile-remote").checked = (data.user.remote_pref === "true");
        }
    } catch(e) { console.error(e); }
}

document.getElementById("saveProfile")?.addEventListener("click", async () => {
    if (!state.currentUser) return;
    const email = state.currentUser.email;
    const title = document.getElementById("profile-title").value;
    const loc = document.getElementById("profile-location").value;
    const remote = document.getElementById("profile-remote").checked ? "true" : "false";
    
    try {
        await apiJson(ENDPOINTS.profile, {
            method: "POST",
            body: JSON.stringify({ email, default_title: title, default_location: loc, remote_pref: remote })
        });
        alert("Profile Saved!");
    } catch(e) { alert("Error saving profile"); }
});

// --- MATCH ---
let selectedFile = null;
async function handleMatchResume() {
    if (!selectedFile) return alert("Upload PDF first");
    const msg = document.getElementById("resumemessage");
    const resBox = document.getElementById("match-results");
    msg.textContent = "Matching...";
    resBox.innerHTML = "";
    
    const formData = new FormData();
    formData.append("file", selectedFile);
    
    try {
        const res = await fetch(`${API_BASE_URL}${ENDPOINTS.match}?top_k=5`, {
            method: "POST", 
            body: formData 
        });
        const data = await res.json();
        if(!res.ok) throw new Error(data.detail);
        
        const matches = data.match_results || [];
        if(matches.length === 0) resBox.innerHTML = "<p>No matches</p>";
        else {
            resBox.innerHTML = "<ul>" + matches.map(m => `<li><strong>${m.title||m.job_title}</strong> (${(m.score*100).toFixed(1)}%)</li>`).join('') + "</ul>";
        }
        msg.textContent = "Done";
    } catch(e) { msg.textContent = e.message; }
}

// --- MY JOBS ---
async function loadMyJobsData() {
    if (!state.currentUser) return;
    try {
        const r1 = await fetch(`/saved_jobs?email=${state.currentUser.email}`);
        const d1 = await r1.json();
        document.getElementById("saved-jobs").innerHTML = d1.jobs && d1.jobs.length ? "Jobs..." : "<p>No saved jobs</p>";
        
        const r2 = await fetch(`/recommended_jobs?email=${state.currentUser.email}`);
        const d2 = await r2.json();
        document.getElementById("recommended-jobs").innerHTML = d2.jobs && d2.jobs.length ? "Jobs..." : "<p>No recommendations</p>";
    } catch(e) {}
}

// --- INIT LISTENERS ---
document.addEventListener("DOMContentLoaded", () => {
    // Nav
    const moreIcon= document.getElementById("moreIcon");
    const closeBtn= document.getElementById("side-close");
    const overlay= document.getElementById("overlay");
    if (moreIcon) moreIcon.addEventListener("click", (e) => { e.stopPropagation(); togglesSidebar(true); });
    if (closeBtn) closeBtn.addEventListener("click", () => togglesSidebar(false));
    if (overlay) overlay.addEventListener("click", () => togglesSidebar(false));
    document.getElementById("notificon")?.addEventListener("click", (e) => { e.stopPropagation(); document.getElementById("notifdrop").classList.toggle("show"); });
    document.addEventListener("click", () => document.getElementById("notifdrop")?.classList.remove("show"));
    
    document.getElementById("profileIcon")?.addEventListener("click", () => navigateTo('profile'));
    document.getElementById("myjobsIcon")?.addEventListener("click", () => navigateTo('myjobs'));
    document.getElementById("logoutBtn")?.addEventListener("click", () => { state.currentUser=null; navigateTo('login'); });

    // Auth
    document.getElementById("loginbtn")?.addEventListener("click", handleLogin);
    document.getElementById("registerbtn")?.addEventListener("click", handleRegister);
    document.getElementById("registerLinkBtn")?.addEventListener("click", () => navigateTo('register'));
    document.getElementById("loginLink")?.addEventListener("click", () => navigateTo('login'));
    
    // Search
    document.getElementById("searchBtn")?.addEventListener("click", loadAllJobs);
    
    // Match
    const dz = document.getElementById("resume-dropzone");
    const fi = document.getElementById("resume-input");
    if(dz) {
        dz.addEventListener("click", () => fi.click());
        fi.addEventListener("change", () => { selectedFile=fi.files[0]; document.getElementById("resume-filename").textContent=selectedFile.name; });
        dz.addEventListener("dragover", e=>e.preventDefault());
        dz.addEventListener("drop", e=>{ e.preventDefault(); selectedFile=e.dataTransfer.files[0]; document.getElementById("resume-filename").textContent=selectedFile.name; });
    }
    document.getElementById("matchResume")?.addEventListener("click", handleMatchResume);

    navigateTo('login');
});