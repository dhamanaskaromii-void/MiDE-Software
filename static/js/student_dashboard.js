
document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const sidebarOverlay = document.getElementById("sidebarOverlay");

    // OPEN SIDEBAR
    function openSidebar() {

        if (!sidebar || !menuToggle || !sidebarOverlay) return;

        sidebar.classList.add("open");
        sidebarOverlay.classList.add("show");

        document.body.classList.add("menu-open");

        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute(
            "aria-label",
            "Close navigation menu"
        );
    }


    // CLOSE SIDEBAR
    function closeSidebar() {

        if (!sidebar || !menuToggle || !sidebarOverlay) return;

        sidebar.classList.remove("open");
        sidebarOverlay.classList.remove("show");

        document.body.classList.remove("menu-open");

        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute(
            "aria-label",
            "Open navigation menu"
        );
    }


    // MOBILE MENU TOGGLE
    if (menuToggle && sidebar && sidebarOverlay) {

        menuToggle.addEventListener("click", function () {

            const isOpen = sidebar.classList.contains("open");

            if (isOpen) {
                closeSidebar();
            } else {
                openSidebar();
            }

        });


        // CLOSE WHEN CLICKING OUTSIDE SIDEBAR
        sidebarOverlay.addEventListener("click", closeSidebar);


        // CLOSE AFTER CLICKING NAVIGATION LINKS
        sidebar.querySelectorAll(".nav-link").forEach(function (link) {

            link.addEventListener("click", closeSidebar);

        });


        // CLOSE USING ESCAPE KEY
        document.addEventListener("keydown", function (event) {

            if (event.key === "Escape") {
                closeSidebar();
            }

        });


        // CLOSE MENU ON DESKTOP RESIZE
        window.addEventListener("resize", function () {

            if (window.innerWidth > 760) {
                closeSidebar();
            }

        });

    }


    // CURRENT DATE
    const dateElement = document.getElementById("currentDate");

    if (dateElement) {

        const today = new Date();

        dateElement.textContent = new Intl.DateTimeFormat("en-IN", {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric"
        }).format(today);

    }

});
