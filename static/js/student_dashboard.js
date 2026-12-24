document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const sidebarOverlay = document.getElementById("sidebarOverlay");

    function closeSidebar() {
        if (!sidebar || !menuToggle || !sidebarOverlay) return;
        sidebar.classList.remove("open");
        sidebarOverlay.classList.remove("show");
        document.body.classList.remove("menu-open");
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Open navigation menu");
    }

    function openSidebar() {
        if (!sidebar || !menuToggle || !sidebarOverlay) return;
        sidebar.classList.add("open");
        sidebarOverlay.classList.add("show");
        document.body.classList.add("menu-open");
        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute("aria-label", "Close navigation menu");
    }

    if (sidebar && menuToggle && sidebarOverlay) {
        menuToggle.addEventListener("click", function () {
            sidebar.classList.contains("open") ? closeSidebar() : openSidebar();
        });
        sidebarOverlay.addEventListener("click", closeSidebar);
        sidebar.querySelectorAll(".nav-link").forEach(function (link) {
            link.addEventListener("click", closeSidebar);
        });
        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") closeSidebar();
        });
        window.addEventListener("resize", function () {
            if (window.innerWidth > 760) closeSidebar();
        });
    }
});

/* Dashboard-only date display */
document.addEventListener("DOMContentLoaded", function () {
    const dateElement = document.getElementById("currentDate");
    if (dateElement) {
        dateElement.textContent = new Intl.DateTimeFormat("en-IN", {
            weekday: "long", day: "numeric", month: "long", year: "numeric"
        }).format(new Date());
    }
});
