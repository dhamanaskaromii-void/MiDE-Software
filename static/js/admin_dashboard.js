/* MiDE AURA Admin Dashboard - small interactions */
document.addEventListener("DOMContentLoaded", () => {
    const menuToggle = document.getElementById("menuToggle");
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const dateElement = document.getElementById("currentDate");

    if (dateElement) {
        dateElement.textContent = new Intl.DateTimeFormat("en-IN", {
            weekday: "short", day: "numeric", month: "short", year: "numeric"
        }).format(new Date());
    }

    const openMenu = () => {
        sidebar?.classList.add("open");
        overlay?.classList.add("show");
        document.body.classList.add("menu-open");
        menuToggle?.setAttribute("aria-expanded", "true");
    };
    const closeMenu = () => {
        sidebar?.classList.remove("open");
        overlay?.classList.remove("show");
        document.body.classList.remove("menu-open");
        menuToggle?.setAttribute("aria-expanded", "false");
    };

    menuToggle?.addEventListener("click", () => {
        sidebar?.classList.contains("open") ? closeMenu() : openMenu();
    });
    overlay?.addEventListener("click", closeMenu);
    sidebar?.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", () => {
            if (window.innerWidth <= 760) closeMenu();
        });
    });
    document.addEventListener("keydown", event => {
        if (event.key === "Escape") closeMenu();
    });
    window.addEventListener("resize", () => {
        if (window.innerWidth > 760) closeMenu();
    });
});
