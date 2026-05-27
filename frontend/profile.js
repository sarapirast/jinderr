document.addEventListener("DOMContentLoaded",()=>{
    const profilebox= document.getElementById("profile-info");
    const titleInput= document.getElementById("profile-title");
    const locationInput= document.getElementById("profile-location");
    const remoteCheckbox= document.getElementById("profile-remote");
    const profilemsg= document.getElementById("profilemessage");

    const dropzone= document.getElementById("resume-dropzone");
    const fileInput= document.getElementById("resume-input");
    const matchBtn= document.getElementById("matchResume");
    const resumeMsg= document.getElementById("resumemessage");
    const resumeName= document.getElementById("resume-filename");
    const resultsBox= document.getElementById("match-results");

    if (!profilebox) return;

    let selectedResumeFile= null;

    const email= localStorage.getItem("userEmail");
    if (!email){
        window.location.href= "/login.html";
        return;
    }

    (async ()=>{
        try{
            const response= await fetch(`/profile?email=${encodeURIComponent(email)}`);
            const result= await response.json().catch(()=>null);

            if (!response.ok || !result || !result.user){
                const errorMsg= result?.detail || "Failed to load profile.";
                profilebox.innerHTML= `<p style="color:red;">${errorMsg}</p>`;
                return;
            }

            const user= result.user;
            const remoteVal= user.remote_pref;

            profilebox.innerHTML= `
                <p><strong>Email:</strong> ${user.email}</p>
                ${user.created_at ? `<p><strong>Joined:</strong> ${user.created_at}</p>` : ""}
            `;

            titleInput.value= user.default_title || "";
            locationInput.value= user.default_location || "";
            remoteCheckbox.checked= (remoteVal===true || remoteVal==="true");
        } catch(err){
            console.error("Error loading profile:", err);
            profilebox.innerHTML= `<p style="color:red;">Error loading profile.</p>`;
        }
    })();

    const saveBtn= document.getElementById("saveProfile");
    if (saveBtn){
        saveBtn.addEventListener("click", async ()=>{
            profilemsg.textContent= "Saving...";

            const payload= {
                email,
                default_title: titleInput.value.trim() || null,
                default_location: locationInput.value.trim() || null,
                remote_pref: remoteCheckbox.checked ? "true" : "false"
            };

            try{
                const response= await fetch("/profile",{
                    method:"POST",
                    headers:{"Content-Type":"application/json"},
                    body: JSON.stringify(payload)
                });
                const result= await response.json().catch(()=>null);

                if (response.ok){
                    profilemsg.textContent= "Profile updated!";
                } else{
                    const errorMsg= result?.detail || result?.message || "Failed to update profile.";
                    profilemsg.textContent= errorMsg;
                }
            } catch(err){
                console.error("Error saving profile:", err);
                profilemsg.textContent= "Error saving profile.";
            }
        });
    }


    dropzone.addEventListener("click",()=>{
        fileInput.click();
    });

    fileInput.addEventListener("change",()=>{
        if (fileInput.files && fileInput.files[0]){
            selectedResumeFile= fileInput.files[0];
            resumeName.textContent= `Selected: ${selectedResumeFile.name}`;
            resumeMsg.textContent= "";
        }
    });

    ["dragenter","dragover","dragleave","drop"].forEach((evt)=>{
        dropzone.addEventListener(evt,(e)=>{
            e.preventDefault();
            e.stopPropagation();
        });
    });

    ["dragenter","dragover"].forEach((evt)=>{
        dropzone.addEventListener(evt,()=>{
            dropzone.classList.add("dragover");
        });
    });

    ["dragleave","drop"].forEach((evt)=>{
        dropzone.addEventListener(evt,()=>{
            dropzone.classList.remove("dragover");
        });
    });

    dropzone.addEventListener("drop",(e)=>{
        const file= e.dataTransfer.files && e.dataTransfer.files[0];
        if (!file) return;

        if (file.type!=="application/pdf" && !file.name.toLowerCase().endsWith(".pdf")){
            resumeMsg.textContent= "Please upload a PDF resume.";
            return;
        }
        selectedResumeFile= file;
        resumeName.textContent= `Selected: ${file.name}`;
        resumeMsg.textContent= "";
    });

    if (matchBtn){
        matchBtn.addEventListener("click", async ()=>{
            if (!selectedResumeFile){
                resumeMsg.textContent= "Please choose a resume file first.";
                return;
            }

            resumeMsg.textContent= "Matching jobs...";
            resultsBox.innerHTML= "";

            const formData= new FormData();
            formData.append("file", selectedResumeFile);

            try{
                const response= await fetch("/match?top_k=10",{
                    method:"POST",
                    body: formData
                });
                const result= await response.json().catch(()=>null);

                if (!response.ok){
                    const errorMsg= result?.detail || result?.message || "Failed to match jobs.";
                    resumeMsg.textContent= errorMsg;
                    return;
                }

                const matches= result.match_results || [];
                resumeMsg.textContent= "Here are your top matches:";

                if (!matches.length){
                    resultsBox.innerHTML= "<p>No matches found.</p>";
                    return;
                }

                let html= "<ul>";
                matches.forEach((m)=>{
                    const title= m.title || m.job_title || "Job";
                    const rawScore= m.score;
                    const score= (typeof rawScore==="number" && rawScore.toFixed)
                        ? rawScore.toFixed(3)
                        : (rawScore ?? "");
                    html += `<li><strong>${title}</strong>${score ? ` – score: ${score}` : ""}</li>`;
                });
                html += "</ul>";
                resultsBox.innerHTML= html;
            } catch(err){
                console.error("Error matching jobs:", err);
                resumeMsg.textContent= "Error matching jobs.";
            }
        });
    }
});
