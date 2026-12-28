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

    // Remember a language picked from the menu: the root page opens it from then on.
    document.querySelectorAll("[data-lang]").forEach(function (link) {
        link.addEventListener("click", function () {
            try {
                localStorage.setItem("noteday-lang", link.getAttribute("data-lang"));
            } catch (e) {}
        });
    });

    var nav = document.querySelector(".nav");
    function onScroll() {
        nav.classList.toggle("scrolled", window.scrollY > 8);
    }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    var items = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window)) {
        items.forEach(function (el) {
            el.classList.add("in");
        });
        return;
    }
    var observer = new IntersectionObserver(
        function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("in");
                    observer.unobserve(entry.target);
                }
            });
        },
        { rootMargin: "0px 0px -8% 0px" }
    );
    items.forEach(function (el) {
        observer.observe(el);
    });
})();
