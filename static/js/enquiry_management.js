/* MiDE AURA | Enquiry Management interactions */
document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("enquirySearch");
    const statusFilter = document.getElementById("statusFilter");
    const form = document.getElementById("enquiryFilterForm");
    const rows = Array.from(document.querySelectorAll(".enquiry-row"));
    const noResultsRow = document.getElementById("noResultsRow");
    const shownRows = document.getElementById("shownRows");
    const totalRows = document.getElementById("totalRows");
    const visibleCount = document.getElementById("visibleCount");

    // Apply status color classes based on the actual Django status value.
    document.querySelectorAll(".status-dynamic").forEach((badge) => {
        const row = badge.closest(".enquiry-row");
        const value = (row?.dataset.status || badge.textContent || "")
            .toLowerCase().replaceAll("_", "-").replaceAll(" ", "-");
        badge.classList.add(`status-${value}`);
    });

    // Keep the college page's keyboard shortcut.
    document.addEventListener("keydown", (event) => {
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
            event.preventDefault();
            searchInput?.focus();
        }
    });

    // Message dismissal.
    document.querySelectorAll(".message-close").forEach((button) => {
        button.addEventListener("click", () => button.closest(".message")?.remove());
    });

    // Confirm destructive or conversion actions without changing Django endpoints.
    document.querySelectorAll("form[data-confirm]").forEach((actionForm) => {
        actionForm.addEventListener("submit", (event) => {
            if (!window.confirm(actionForm.dataset.confirm)) event.preventDefault();
        });
    });

    // Client-side preview filtering for already-rendered rows. The Search button
    // still submits GET parameters, preserving the original Django filtering.
    function updateVisibleRows() {
        const term = (searchInput?.value || "").trim().toLowerCase();
        const selected = (statusFilter?.value || "").toLowerCase();
        let shown = 0;

        rows.forEach((row) => {
            const matchesText = row.textContent.toLowerCase().includes(term);
            const rowStatus = (row.dataset.status || "").toLowerCase();
            const matchesStatus = !selected || rowStatus === selected;
            const visible = matchesText && matchesStatus;
            row.hidden = !visible;
            if (visible) shown += 1;
        });

        if (noResultsRow) noResultsRow.hidden = shown !== 0 || rows.length === 0;
        if (shownRows) shownRows.textContent = shown;
        if (totalRows) totalRows.textContent = rows.length;
        if (visibleCount) visibleCount.textContent = `${shown} ${shown === 1 ? "enquiry" : "enquiries"}`;
    }

    searchInput?.addEventListener("input", updateVisibleRows);
    statusFilter?.addEventListener("change", updateVisibleRows);
    updateVisibleRows();

    // When user presses Enter in the search field, submit to Django.
    searchInput?.addEventListener("keydown", (event) => {
        if (event.key === "Enter") form?.requestSubmit();
    });
});
