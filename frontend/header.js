document.addEventListener("DOMContentLoaded",()=>{
    const container= document.getElementById("header-cont");
    if (!container) return;
    fetch("header.html")
    .then((response)=> response.text())
    .then((data)=>{
        container.innerHTML= data;
        initheader();
    })
    .catch((error)=>{
        console.error("Error loading header:", error);
    });
});
function initheader(){
    let isloggedin= false;

    // notification
    const notificon= document.getElementById("notificon");
    const notifdrop= document.getElementById("notifdrop");
    notificon.addEventListener("click",(event)=>{
        event.stopPropagation();
        notifdrop.classList.toggle("show");
    });
    document.addEventListener("click",()=>{
        notifdrop.classList.remove("show")
    });


    // profile
    const profile= document.getElementById("profile");
    if (profile){
        profile.addEventListener("click",()=>{
        if (isloggedin){
            window.location.href="/profile";
        } else{
            window.location.href="/profile";
        }
        });
    }

    // myjobs
    const myjobs= document.getElementById("myjobs");
    if (myjobs){
        myjobs.addEventListener("click",()=>{
            if (!isloggedin){
                window.location.href="/login.html";
            } else{
                window.location.href="/myjobs.html";
            }
        }); 
    }

    // moreicon

    const more= document.getElementById("more");
    const sidebar= document.getElementById("sidebar");
    const overlay= document.getElementById("overlay");
    const closebtn= document.getElementById("side-close");

    function openSidebar(){
        if (!sidebar || !overlay) return;
        sidebar.style.display="block";
        sidebar.classList.add("open");
        overlay.classList.add("show");
    }
    function closeSidebar(){
        if (!sidebar || !overlay) return;
        sidebar.style.display="none";
        sidebar.classList.remove("open");
        overlay.classList.remove("show");
    }
    if (more && closebtn && overlay && sidebar){
        more.addEventListener("click",(event)=>{
            event.stopPropagation();
            openSidebar();
        });
        closebtn.addEventListener("click",(event)=>{
            event.stopPropagation();
            closeSidebar();
        });
        overlay.addEventListener("click",()=>{
            closeSidebar();
        });
        }
    // sidebar navigation
    const loginside= document.getElementById("loginside");
    const logoutside= document.getElementById("logoutside");
    const logoutBtn= document.getElementById("logoutBtn");

    function sidebarUpdate(){
        if (isloggedin){
            loginside.style.display="none";
            logoutside.style.display="block";
        } else{
            loginside.style.display="block";
            logoutside.style.display="none";
        }
    }
    sidebarUpdate();

    // logout
    logoutBtn.addEventListener("click",()=>{
        isloggedin= false;
        sidebarUpdate();
        closeSidebar();
        window.location.href="/login.html";
    });
}