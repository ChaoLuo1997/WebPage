(function () {
    // The language menu closes when anything outside it is clicked, or with Escape.
    var languages = document.querySelector(".languages");
    document.addEventListener("click", function (event) {
        if (!languages.contains(event.target)) languages.open = false;
    });
    languages.addEventListener("keydown", function (event) {
        if (event.key !== "Escape" || !languages.open) return;
        languages.open = false;
        languages.querySelector("summary").focus();
    });
})();
