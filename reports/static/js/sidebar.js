document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebar-overlay");
    const menuToggle = document.getElementById("menu-toggle");
    const sidebarClose = document.getElementById("sidebar-close");
    const sidebarCollapse = document.getElementById("sidebar-collapse");

    if (!sidebar) return;

    // Mobile toggle
    if (menuToggle && sidebarClose && overlay) {
        menuToggle.addEventListener("click", () => {
            sidebar.classList.add("show");
            overlay.classList.add("show");
            menuToggle.style.display = "none";
        });

        function closeSidebar() {
            sidebar.classList.remove("show");
            overlay.classList.remove("show");
            menuToggle.style.display = "inline-block";
        }

        sidebarClose.addEventListener("click", closeSidebar);
        overlay.addEventListener("click", closeSidebar);
    }

    // Tablet collapse/expand
    if (sidebarCollapse) {
        sidebarCollapse.addEventListener("click", () => {
            sidebar.classList.toggle("collapsed");
        });
    }
});
