document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const overlay = document.getElementById("sidebarOverlay");
    if (!sidebar || !menuToggle || !overlay) return;

    function closeSidebar() {
        sidebar.classList.remove("open");
        overlay.classList.remove("show");
        document.body.classList.remove("menu-open");
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Open navigation menu");
    }
    function openSidebar() {
        sidebar.classList.add("open");
        overlay.classList.add("show");
        document.body.classList.add("menu-open");
        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute("aria-label", "Close navigation menu");
    }
    menuToggle.addEventListener("click", () => sidebar.classList.contains("open") ? closeSidebar() : openSidebar());
    overlay.addEventListener("click", closeSidebar);
    sidebar.querySelectorAll("a").forEach(link => link.addEventListener("click", closeSidebar));
    document.addEventListener("keydown", event => { if (event.key === "Escape") closeSidebar(); });
    window.addEventListener("resize", () => { if (window.innerWidth > 900) closeSidebar(); });
    window.addEventListener("pageshow", closeSidebar);
});
