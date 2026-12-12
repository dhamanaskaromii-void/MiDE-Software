document.addEventListener("DOMContentLoaded", function () {
    const body = document.getElementById("collegeTableBody");
    const search = document.getElementById("collegeSearch");
    const filter = document.getElementById("statusFilter");
    const clear = document.getElementById("clearFilters");
    const noResults = document.getElementById("noResultsRow");
    if (!body || !search || !filter) return;

    const rows = Array.from(body.querySelectorAll(".college-row"));
    const total = rows.length;
    const active = rows.filter(row => row.dataset.status === "active").length;
    const inactive = total - active;

    document.getElementById("totalCount").textContent = total;
    document.getElementById("activeCount").textContent = active;
    document.getElementById("inactiveCount").textContent = inactive;
    document.getElementById("totalRows").textContent = total;

    function applyFilters() {
        const query = search.value.trim().toLocaleLowerCase();
        const status = filter.value;
        let visible = 0;

        rows.forEach(row => {
            const matchesText = row.textContent.toLocaleLowerCase().includes(query);
            const matchesStatus = status === "all" || row.dataset.status === status;
            const show = matchesText && matchesStatus;
            row.hidden = !show;
            if (show) visible++;
        });

        noResults.hidden = visible !== 0 || total === 0;
        document.getElementById("shownRows").textContent = visible;
        document.getElementById("visibleCount").textContent =
            visible + (visible === 1 ? " college" : " colleges");
    }

    search.addEventListener("input", applyFilters);
    filter.addEventListener("change", applyFilters);

    clear.addEventListener("click", function () {
        search.value = "";
        filter.value = "all";
        applyFilters();
        search.focus();
    });

    document.addEventListener("keydown", function (event) {
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
            event.preventDefault();
            search.focus();
        }
        if (event.key === "Escape" && document.activeElement === search) {
            search.value = "";
            applyFilters();
            search.blur();
        }
    });

    body.addEventListener("click", function (event) {
        const link = event.target.closest("[data-delete-college]");
        if (!link) return;
        const name = link.dataset.deleteCollege || "this college";
        if (!window.confirm('Continue to delete "' + name + '"?')) {
            event.preventDefault();
        }
    });

    document.querySelectorAll(".message-close").forEach(button => {
        button.addEventListener("click", function () {
            const message = button.closest(".message");
            if (!message) return;
            message.style.opacity = "0";
            message.style.transform = "translateY(-5px)";
            window.setTimeout(() => message.remove(), 180);
        });
    });

    applyFilters();
});
