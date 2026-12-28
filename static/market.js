const form = document.getElementById("marketForm");
const button = document.getElementById("marketPredictBtn");

if (form && button) {
    form.addEventListener("submit", function () {
        button.textContent = "Predicting market price...";
        button.disabled = true;
    });
}