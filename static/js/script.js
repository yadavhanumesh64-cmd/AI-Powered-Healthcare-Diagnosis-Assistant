// ==========================================
// AI Healthcare Assistant - JavaScript
// ==========================================


// ==========================================
// Confirm Delete
// ==========================================

function confirmDelete() {

    return confirm(
        "Are you sure you want to delete this diagnosis record?"
    );

}


// ==========================================
// Search History
// ==========================================

function searchHistory() {

    const input =
        document.getElementById("historySearch");

    if (!input) {
        return;
    }

    const filter =
        input.value.toLowerCase();

    const rows =
        document.querySelectorAll(
            "#historyTable tbody tr"
        );

    rows.forEach(function(row) {

        const text =
            row.innerText.toLowerCase();

        if (text.includes(filter)) {

            row.style.display = "";

        } else {

            row.style.display = "none";

        }

    });

}


// ==========================================
// Loading Message
// ==========================================

function showLoading() {

    const button =
        document.getElementById("predictButton");

    if (!button) {
        return;
    }

    button.disabled = true;

    button.innerText =
        "⏳ Analyzing Symptoms...";

}


// ==========================================
// Symptom Selection Counter
// ==========================================

function updateSymptomCount() {

    const checkboxes =
        document.querySelectorAll(
            'input[name="symptoms"]:checked'
        );

    const counter =
        document.getElementById("symptomCount");

    if (counter) {

        counter.innerText =
            checkboxes.length +
            " symptom(s) selected";

    }

}