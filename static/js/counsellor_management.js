document.addEventListener("DOMContentLoaded", () => {
    const search = document.getElementById("counsellorSearch");
    const filter = document.getElementById("statusFilter");
    const rows = [...document.querySelectorAll(".counsellor-row")];
    const noResults = document.getElementById("noResultsRow");

    const active = rows.filter(row => row.dataset.status === "active").length;
    const inactive = rows.filter(row => row.dataset.status === "inactive").length;
    document.getElementById("totalCount").textContent = rows.length;
    document.getElementById("activeCount").textContent = active;
    document.getElementById("inactiveCount").textContent = inactive;
    document.getElementById("totalRows").textContent = rows.length;

    document.addEventListener("keydown", event => {
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
            event.preventDefault(); search?.focus();
        }
    });
    document.querySelectorAll(".message-close").forEach(button => {
        button.addEventListener("click", () => button.closest(".message")?.remove());
    });
    document.querySelectorAll("form[data-confirm]").forEach(form => {
        form.addEventListener("submit", event => {
            if (!window.confirm(form.dataset.confirm)) event.preventDefault();
        });
    });

    function filterRows() {
        const term = (search?.value || "").trim().toLowerCase();
        const status = filter?.value || "all";
        let shown = 0;
        rows.forEach(row => {
            const matchesText = row.textContent.toLowerCase().includes(term);
            const matchesStatus = status === "all" || row.dataset.status === status;
            const visible = matchesText && matchesStatus;
            row.hidden = !visible;
            if (visible) shown++;
        });
        if (noResults) noResults.hidden = shown !== 0 || rows.length === 0;
        document.getElementById("shownRows").textContent = shown;
        document.getElementById("visibleCount").textContent = `${shown} ${shown === 1 ? "counsellor" : "counsellors"}`;
    }
    search?.addEventListener("input", filterRows);
    filter?.addEventListener("change", filterRows);
    document.getElementById("clearFilters")?.addEventListener("click", () => {
        if (search) search.value = "";
        if (filter) filter.value = "all";
        filterRows();
    });
    filterRows();
});
