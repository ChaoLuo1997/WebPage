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

    // A spin as in the app. The wheel follows WheelSpinMotion: a short ramp up, then a cosine coast
    // to rest. The pointer follows WheelPointerSpring: every sector edge knocks it aside about its
    // dot, and a spring of 0.18 s response and 0.56 damping brings it back.
    var SPIN_SECONDS = 4;

    function spin(rotor, pointer, from, to, span, finish) {
        var ramp = Math.min(0.36, SPIN_SECONDS * 0.12);
        var coast = SPIN_SECONDS - ramp;
        var peak = (to - from) / (0.5 * ramp + 0.5 * coast);
        var stiffness = Math.pow(2 * Math.PI / 0.18, 2);
        var damping = 4 * Math.PI * 0.56 / 0.18;
        var STEP = 1 / 480;
        var start = null, time = 0, angle = from, tilt = 0, velocity = 0;

        function angleAt(time) {
            if (time >= SPIN_SECONDS) return to;
            if (time < ramp) return from + 0.5 * peak * (time - ramp * Math.sin(Math.PI * time / ramp) / Math.PI);
            var coasting = time - ramp;
            return from + 0.5 * peak * (ramp + coasting + coast * Math.sin(Math.PI * coasting / coast) / Math.PI);
        }

        // Sector edges lie half a sector away from the middles.
        function edgesPassed(angle) {
            return Math.floor(angle / span + 0.5);
        }

        function frame(now) {
            if (start === null) start = now;
            var elapsed = (now - start) / 1000;
            // A page coming back from the background skips what it missed.
            if (elapsed - time > 0.5) {
                time = elapsed;
                angle = angleAt(time);
                tilt = velocity = 0;
            }
            for (; time + STEP <= elapsed; time += STEP) {
                var next = angleAt(time + STEP);
                if (edgesPassed(next) > edgesPassed(angle)) {
                    var speed = (next - angle) / STEP * Math.PI / 180;
                    velocity = -(250 + 1000 * Math.sqrt(Math.min(speed / 26, 1)));
                }
                angle = next;
                velocity += (-stiffness * tilt - damping * velocity) * STEP;
                tilt += velocity * STEP;
            }
            if (Math.abs(tilt) < 0.05 && Math.abs(velocity) < 1) tilt = velocity = 0;
            rotor.style.transform = "rotate(" + angleAt(elapsed) + "deg)";
            pointer.setAttribute("transform", "rotate(" + tilt.toFixed(3) + ")");
            if (elapsed < SPIN_SECONDS || tilt || velocity) requestAnimationFrame(frame);
            else finish();
        }
        requestAnimationFrame(frame);
    }

    // The wheel
    (function () {
        var spinner = document.querySelector(".spinner");
        var rotor = spinner.querySelector(".rotor");
        var pointer = spinner.querySelector(".pointer");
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
            var start = angle;
            angle += turn + (calm.matches ? 0 : 360 * Math.round(SPIN_SECONDS));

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

            if (calm.matches) {
                rotor.style.transform = "rotate(" + angle + "deg)";
                finish();
                return;
            }
            result.firstElementChild.textContent = "\u00a0";
            button.disabled = true;
            button.textContent = spinner.dataset.running;
            spin(rotor, pointer, start, angle, span, finish);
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
