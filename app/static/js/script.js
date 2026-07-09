
window.addEventListener("load", () => {

  // -------------------- Tailwind Configuration --------------------
tailwind.config = {
    darkMode: "class",
    theme: {
        extend: {
            colors: {
                "primary": "#2A52BE",
                "secondary": "#2E8B57",
                "background-light": "#F0F2F5",
                "background-dark": "#101c22",
            },
            fontFamily: {
                "display": ["Public Sans", "sans-serif"]
            },
            borderRadius: {
                "DEFAULT": "0.5rem",
                "lg": "1rem",
                "xl": "1.5rem",
                "full": "9999px"
            },
        },
    },
};


// -------------------- Highlight Active Menu Item --------------------
const currentPath = window.location.pathname.replace(/\/$/, ""); // remove trailing slash
const navLinks = document.querySelectorAll("aside nav a");

navLinks.forEach(link => {
    const linkPath = new URL(link.href).pathname.replace(/\/$/, ""); // remove trailing slash
    if (currentPath === linkPath) {
        navLinks.forEach(l => l.classList.remove("bg-primary/10", "text-primary", "font-bold"));
        link.classList.add("bg-primary/10", "text-primary", "font-bold");
    }
});

// -------------------- Timer for Flash Messages --------------------
const flashMessages = document.querySelectorAll(".flash-container");
  flashMessages.forEach(msg => {
    msg.style.transition = "opacity 0.5s ease";
    setTimeout(() => {
      msg.style.opacity = "0";
      setTimeout(() => msg.remove(), 500);  
    }, 4000);
  });


//--------------------- Mobile sidebar toggle --------------------------
  const openSidebarBtn = document.getElementById('open-sidebar');
  const closeSidebarBtn = document.getElementById('close-sidebar');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebar-overlay');

  function openSidebar() {
    sidebar.classList.remove('-translate-x-full');
    overlay.classList.remove('hidden');
  }

  function closeSidebar() {
    sidebar.classList.add('-translate-x-full');
    overlay.classList.add('hidden');
  }

  if (openSidebarBtn && sidebar) {
    openSidebarBtn.addEventListener('click', openSidebar);
  }
  if (closeSidebarBtn && sidebar) {
    closeSidebarBtn.addEventListener('click', closeSidebar);
  }

});
