(function () {
    // Randlet's App Store ID (the number in its App Store link). While it is empty the pages say
    // "coming soon"; filling it in shows the App Store badges and the Download button instead.
    var APP_STORE_ID = "";

    if (APP_STORE_ID) {
        document.querySelectorAll("[data-store-link]").forEach(function (link) {
            link.href = document.body.dataset.store + APP_STORE_ID;
            link.hidden = false;
        });
        document.querySelectorAll("[data-soon]").forEach(function (el) {
            el.hidden = true;
        });
    }

    // Remember a language picked from the switcher so the root page stops auto-redirecting.
    document.querySelectorAll("[data-lang]").forEach(function (link) {
        link.addEventListener("click", function () {
            try {
                localStorage.setItem("randlet-lang", link.getAttribute("data-lang"));
            } catch (e) {}
        });
    });

    var calm = window.matchMedia("(prefers-reduced-motion: reduce)");

    // An even pick from 0..<count: values past the last whole multiple are drawn again.
    function pick(count) {
        var limit = Math.floor(4294967296 / count) * count;
        var box = new Uint32Array(1);
        do {
            crypto.getRandomValues(box);
        } while (box[0] >= limit);
        return box[0] % count;
    }

    // The wheel
    (function () {
        var spinner = document.querySelector(".spinner");
        var rotor = spinner.querySelector(".rotor");
        var slices = rotor.querySelectorAll(".slice");
        var result = spinner.querySelector(".result");
        var button = spinner.querySelector(".key");
        var angle = 0;

        button.addEventListener("click", function () {
            var index = pick(slices.length);
            var span = 360 / slices.length;
            // Stop anywhere in the sector but its very edges.
            var offset = (pick(1000) / 1000 - 0.5) * span * 0.8;
            var target = -index * span + offset;
            var turn = (((target - angle) % 360) + 360) % 360;
            angle += turn + (calm.matches ? 0 : 360 * 5);

            rotor.classList.remove("decided");
            result.classList.remove("decided");
            slices.forEach(function (slice) {
                slice.classList.remove("win");
            });

            function finish() {
                var slice = slices[index];
                slice.classList.add("win");
                rotor.classList.add("decided");
                result.style.setProperty("--color", slice.dataset.color);
                result.firstElementChild.textContent = slice.querySelector("text").textContent;
                result.classList.add("decided");
                button.disabled = false;
                button.textContent = spinner.dataset.again;
            }

            if (calm.matches || !rotor.animate) {
                rotor.style.transform = "rotate(" + angle + "deg)";
                finish();
                return;
            }
            result.firstElementChild.textContent = "\u00a0";
            button.disabled = true;
            button.textContent = spinner.dataset.running;
            var from = rotor.style.transform || "rotate(0deg)";
            var to = "rotate(" + angle + "deg)";
            rotor.style.transform = to;
            rotor.animate([{ transform: from }, { transform: to }], {
                duration: 4200,
                easing: "cubic-bezier(0.2, 0.7, 0.1, 1)"
            }).onfinish = finish;
        });
    })();

    // The tool cards
    function draw(tool) {
        var kind = tool.dataset.tool;
        if (kind === "dice") return 1 + pick(6) + " + " + (1 + pick(6));
        if (kind === "number") return String(1 + pick(100));
        var options = tool.dataset.options.split("|");
        return options[pick(options.length)];
    }

    document.querySelectorAll(".tool").forEach(function (tool) {
        var slip = tool.querySelector(".slip");
        tool.addEventListener("click", function () {
            if (tool.classList.contains("drawing")) return;
            var answer = draw(tool);
            if (calm.matches) {
                slip.textContent = answer;
                return;
            }
            tool.classList.add("drawing");
            slip.textContent = "…";
            setTimeout(function () {
                tool.classList.remove("drawing");
                slip.textContent = answer;
            }, 700);
        });
    });
})();
