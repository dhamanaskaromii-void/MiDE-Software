document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const menuToggle = document.getElementById("menuToggle");
    const mobileQuery = window.matchMedia("(max-width: 760px)");

    const closeMenu = () => {
        sidebar?.classList.remove("open");
        overlay?.classList.remove("show");
        menuToggle?.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
    };

    const openMenu = () => {
        if (!sidebar || !mobileQuery.matches) return;
        sidebar.classList.add("open");
        overlay?.classList.add("show");
        menuToggle?.setAttribute("aria-expanded", "true");
        document.body.style.overflow = "hidden";
    };

    menuToggle?.setAttribute("aria-expanded", "false");
    menuToggle?.addEventListener("click", () => {
        sidebar?.classList.contains("open") ? closeMenu() : openMenu();
    });
    overlay?.addEventListener("click", closeMenu);

    document.addEventListener("keydown", event => {
        if (event.key === "Escape") closeMenu();
    });

    sidebar?.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", () => {
            if (mobileQuery.matches) closeMenu();
        });
    });

    const handleViewportChange = event => {
        if (!event.matches) closeMenu();
    };
    if (mobileQuery.addEventListener) {
        mobileQuery.addEventListener("change", handleViewportChange);
    } else {
        mobileQuery.addListener(handleViewportChange);
    }

    const dateElement = document.getElementById("currentDateTime");
    if (dateElement) {
        dateElement.textContent = new Intl.DateTimeFormat("en-IN", {
            weekday: "short", day: "2-digit", month: "short", year: "numeric"
        }).format(new Date());
    }
});
