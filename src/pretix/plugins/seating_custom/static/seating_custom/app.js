document.addEventListener("DOMContentLoaded", function () {

    const selected = new Set();
    const hidden = document.getElementById("selected-seats");
    const debug = document.getElementById("debug");

    // Initialize pre-selected seats (after POST reload)
    document.querySelectorAll(".seat.selected").forEach(btn => {
        if (!btn.disabled) {
            selected.add(btn.dataset.seat);
        }
    });

    updateUI();

    document.querySelectorAll(".seat").forEach(btn => {

        // 🚫 Ignore already booked seats
        if (btn.disabled) return;

        btn.addEventListener("click", () => {
            const seat = btn.dataset.seat;

            if (selected.has(seat)) {
                selected.delete(seat);
                btn.classList.remove("selected");
            } else {
                selected.add(seat);
                btn.classList.add("selected");
            }

            updateUI();
        });
    });

    // Prevent submitting empty selection
    document.querySelector("form").addEventListener("submit", function (e) {
        if (selected.size === 0) {
            alert("Please select at least one seat.");
            e.preventDefault();
        }
    });

    function updateUI() {
        const seatsArray = Array.from(selected);
        hidden.value = seatsArray.join(",");
        debug.textContent = seatsArray.join(",") || "NONE";
    }

});