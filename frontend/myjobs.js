document.addEventListener("DOMContentLoaded", ()=>{
    const savedBox= document.getElementById("saved-jobs");
    const recBox= document.getElementById("recommended-jobs");
    const msg= document.getElementById("myjobsmessage");

    if (!savedBox || !recBox) return;

    const email= localStorage.getItem("userEmail");
    if (!email){
        window.location.href= "/login.html";
        return;
    }

    function renderJobs(container, jobs, emptyText){
        if (!jobs || !jobs.length){
            container.innerHTML= `<p>${emptyText}</p>`;
            return;
        }
        let html= ""
        jobs.forEach((job)=>{
            const title= job.title || job.job_title || "Job";
            const company= job.company || job.company_name || job.org || "";
            const location= job.location || job.job_location || "";
            const source= job.source || job.provider || "";
            const url= job.url || job.link || job.job_url || "";

            html += `<div class="job-card">
                <p><strong>${title}</strong>${company ? ` – ${company}` : ""}</p>
                ${location ? `<p>${location}</p>` : ""}
                ${source ? `<p class="small-text">Source: ${source}</p>` : ""}
                ${url ? `<p><a href="${url}" target="_blank">View job</a></p>` : ""}
            </div>`
        })
        container.innerHTML= html
    }

    async function loadSavedJobs(){
        try{
            const response= await fetch(`/saved_jobs?email=${encodeURIComponent(email)}`);
            const result= await response.json().catch(()=>null);

            if (!response.ok){
                const errorMsg= result?.detail || "Failed to load saved jobs.";
                msg.textContent= errorMsg;
                renderJobs(savedBox, [], "No saved jobs yet.");
                return;
            }

            const jobs= result.jobs || [];
            renderJobs(savedBox, jobs, "No saved jobs yet.");
        } catch(err){
            console.error("Error loading saved jobs:", err);
            msg.textContent= "Error loading saved jobs.";
            renderJobs(savedBox, [], "No saved jobs yet.");
        }
    }

    async function loadRecommendedJobs(){
        try{
            const response= await fetch(`/recommended_jobs?email=${encodeURIComponent(email)}`);
            const result= await response.json().catch(()=>null);

            if (!response.ok){
                const errorMsg= result?.detail || "Failed to load recommended jobs.";
                msg.textContent= errorMsg;
                renderJobs(recBox, [], "No recommendations yet.");
                return;
            }

            const jobs= result.jobs || [];
            renderJobs(recBox, jobs, "No recommendations yet.");
        } catch(err){
            console.error("Error loading recommended jobs:", err);
            msg.textContent= "Error loading recommended jobs.";
            renderJobs(recBox, [], "No recommendations yet.");
        }
    }
    loadSavedJobs()
    loadRecommendedJobs()
});
