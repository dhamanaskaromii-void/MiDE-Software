document.addEventListener("DOMContentLoaded", function () {

    // Personalised greeting
    const welcomeTime = document.getElementById("welcomeTime");

    if (welcomeTime) {
        const hour = new Date().getHours();

        if (hour < 12) {
            welcomeTime.textContent = "GOOD MORNING";
        } else if (hour < 17) {
            welcomeTime.textContent = "GOOD AFTERNOON";
        } else {
            welcomeTime.textContent = "GOOD EVENING";
        }
    }

    // Highlight the current sidebar destination
    const currentPath = window.location.pathname.replace(/\/+$/, "");

    document.querySelectorAll(".sidebar-link").forEach(function (link) {
        const linkPath = new URL(link.href, window.location.origin)
            .pathname.replace(/\/+$/, "");

        const isCurrentPage = linkPath === currentPath;
        link.classList.toggle("active", isCurrentPage);

        if (isCurrentPage) {
            link.setAttribute("aria-current", "page");
        } else {
            link.removeAttribute("aria-current");
        }
    });

    // Mobile sidebar controls
    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const sidebarOverlay = document.getElementById("sidebarOverlay");

    if (!sidebar || !menuToggle || !sidebarOverlay) {
        return;
    }

    function openSidebar() {
        sidebar.classList.add("is-open");
        sidebarOverlay.classList.add("is-visible");
        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute("aria-label", "Close navigation menu");
        document.body.style.overflow = "hidden";
    }

    function closeSidebar() {
        sidebar.classList.remove("is-open");
        sidebarOverlay.classList.remove("is-visible");
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Open navigation menu");
        document.body.style.overflow = "";
    }

    menuToggle.addEventListener("click", function () {
        if (sidebar.classList.contains("is-open")) {
            closeSidebar();
        } else {
            openSidebar();
        }
    });

    sidebarOverlay.addEventListener("click", closeSidebar);

    sidebar.querySelectorAll(".sidebar-link").forEach(function (link) {
        link.addEventListener("click", closeSidebar);
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeSidebar();
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 760) {
            closeSidebar();
        }
    });
});
