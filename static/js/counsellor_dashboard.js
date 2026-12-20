document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const menuToggle = document.getElementById("menuToggle");
    const sidebarClose = document.getElementById("sidebarClose");

    const openMenu = () => {
        sidebar?.classList.add("open");
        overlay?.classList.add("show");
        menuToggle?.setAttribute("aria-expanded", "true");
        document.body.style.overflow = "hidden";
    };

    const closeMenu = () => {
        sidebar?.classList.remove("open");
        overlay?.classList.remove("show");
        menuToggle?.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
    };

    menuToggle?.addEventListener("click", openMenu);
    sidebarClose?.addEventListener("click", closeMenu);
    overlay?.addEventListener("click", closeMenu);

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") closeMenu();
    });

    // Display the current date and time in the dashboard header.
    const dateElement = document.getElementById("currentDateTime");
    const updateDateTime = () => {
        if (!dateElement) return;
        dateElement.textContent = new Intl.DateTimeFormat("en-IN", {
            weekday: "short", day: "2-digit", month: "short", year: "numeric"
        }).format(new Date());
    };
    updateDateTime();

    // Dismiss Django messages without refreshing the page.
    document.querySelectorAll(".message-close").forEach((button) => {
        button.addEventListener("click", () => {
            const message = button.closest(".message-item");
            if (message) {
                message.style.opacity = "0";
                message.style.transform = "translateY(-5px)";
                window.setTimeout(() => message.remove(), 180);
            }
        });
    });

    // Animate the statistic values when they enter the page.
    document.querySelectorAll(".count-up").forEach((counter) => {
        const target = Number.parseInt(counter.dataset.count || counter.textContent, 10);
        if (!Number.isFinite(target) || target <= 0) return;

        const duration = 650;
        const startTime = performance.now();
        const animate = (now) => {
            const progress = Math.min((now - startTime) / duration, 1);
            counter.textContent = Math.floor(target * progress).toLocaleString("en-IN");
            if (progress < 1) requestAnimationFrame(animate);
        };
        requestAnimationFrame(animate);
    });
});
