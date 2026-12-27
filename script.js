const form = document.getElementById("cropForm");
const button = document.getElementById("predictBtn");

form.addEventListener("submit", function () {
    button.textContent = "Predicting crop...";
    button.disabled = true;
});