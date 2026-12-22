document.addEventListener("DOMContentLoaded", () => {

    const motionReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const hoverCapable = window.matchMedia("(hover: hover) and (pointer: fine)").matches;

    // Pointer effects are CSS-variable driven and batched to one paint per frame.
    if (!motionReduced && hoverCapable) {
        const tiltCards = document.querySelectorAll(
            ".feature-card, .raha-card, .profile-link, .auth-card, .mood-card"
        );
        tiltCards.forEach((card) => {
            card.classList.add("raha-tilt-card");
            let frame = 0;
            card.addEventListener("pointermove", (event) => {
                const bounds = card.getBoundingClientRect();
                const x = (event.clientX - bounds.left) / bounds.width;
                const y = (event.clientY - bounds.top) / bounds.height;
                cancelAnimationFrame(frame);
                frame = requestAnimationFrame(() => {
                    card.style.setProperty("--tilt-x", `${((.5 - y) * 7).toFixed(2)}deg`);
                    card.style.setProperty("--tilt-y", `${((x - .5) * 8).toFixed(2)}deg`);
                    card.style.setProperty("--spot-x", `${(x * 100).toFixed(1)}%`);
                    card.style.setProperty("--spot-y", `${(y * 100).toFixed(1)}%`);
                });
            }, { passive: true });
            card.addEventListener("pointerleave", () => {
                card.style.setProperty("--tilt-x", "0deg");
                card.style.setProperty("--tilt-y", "0deg");
                card.style.setProperty("--spot-x", "50%");
                card.style.setProperty("--spot-y", "50%");
            }, { passive: true });
        });

        const ambient = document.querySelector(".ambient-scene");
        if (ambient) {
            let ambientFrame = 0;
            let pointerX = 0;
            let pointerY = 0;
            window.addEventListener("pointermove", (event) => {
                pointerX = (event.clientX / window.innerWidth - .5) * 14;
                pointerY = (event.clientY / window.innerHeight - .5) * 14;
                if (ambientFrame) return;
                ambientFrame = requestAnimationFrame(() => {
                    ambient.style.setProperty("--ambient-x", `${pointerX.toFixed(1)}px`);
                    ambient.style.setProperty("--ambient-y", `${pointerY.toFixed(1)}px`);
                    ambientFrame = 0;
                });
            }, { passive: true });
            window.addEventListener("scroll", () => {
                ambient.style.setProperty("--ambient-scroll", `${Math.min(window.scrollY * .025, 36).toFixed(1)}px`);
            }, { passive: true });
        }
    }

    const revealItems = document.querySelectorAll(
        ".feature-card, .step-card, .mission-card, .why-card, .about-feature-card"
    );
    if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        const revealObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.12 });
        revealItems.forEach((item) => {
            item.classList.add("js-reveal");
            revealObserver.observe(item);
        });
    }

    document.querySelectorAll("audio[data-session-enabled='true']").forEach((audio) => {
        let lastPositionUpdate = 0;
        let queuedRequest = Promise.resolve();
        const sendStatus = (status) => {
            const payload = new URLSearchParams({
                pk: audio.dataset.audioId,
                audio_status: status,
                audio_position: String(Math.floor(audio.currentTime || 0)),
            });
            queuedRequest = queuedRequest.then(() => fetch(audio.dataset.sessionUrl, {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
                    "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]")?.value || "",
                },
                body: payload,
            })).catch(() => {});
        };
        audio.addEventListener("play", () => sendStatus("playing"));
        audio.addEventListener("pause", () => {
            if (!audio.ended) sendStatus("paused");
        });
        audio.addEventListener("ended", () => sendStatus("completed"));
        audio.addEventListener("timeupdate", () => {
            const position = Math.floor(audio.currentTime || 0);
            if (position - lastPositionUpdate >= 15) {
                lastPositionUpdate = position;
                sendStatus("playing");
            }
        });
    });

    document.querySelectorAll("[data-breathing-practice]").forEach((practice) => {
        const orb = practice.querySelector(".breathing-orb");
        const label = practice.querySelector("[data-breath-label]");
        const remaining = practice.querySelector("[data-breath-remaining]");
        const progress = practice.querySelector("[data-breath-progress]");
        const toggleButton = practice.querySelector("[data-breath-toggle]");
        const duration = Number(practice.dataset.duration) || 120;
        const faNumber = (value) => new Intl.NumberFormat("fa-IR").format(value);
        const phases = [
            { label: "دم بگیر", seconds: Number(practice.dataset.inhale) || 4, shape: "inhale" },
            { label: "آرام مکث کن", seconds: Number(practice.dataset.hold) || 0, shape: "hold" },
            { label: "آرام بازدم کن", seconds: Number(practice.dataset.exhale) || 6, shape: "exhale" },
        ].filter((phase) => phase.seconds > 0);
        let interval;
        let isRunning = false;
        let elapsed = 0;
        let phaseIndex = 0;
        let phaseElapsed = 0;
        const showPhase = () => {
            const phase = phases[phaseIndex];
            label.textContent = `${phase.label} · ${faNumber(phase.seconds - phaseElapsed)}`;
            orb.className = `breathing-orb ${phase.shape}`;
            orb.style.setProperty("--phase-duration", `${phase.seconds}s`);
        };
        const updateProgress = () => {
            const percent = Math.min(100, Math.round((elapsed / duration) * 100));
            progress.style.width = `${percent}%`;
            practice.querySelector("[role=progressbar]").setAttribute("aria-valuenow", String(percent));
        };
        remaining.textContent = faNumber(duration);
        const pause = () => {
            window.clearInterval(interval);
            interval = null;
            isRunning = false;
            toggleButton.textContent = elapsed ? "ادامه تمرین" : "شروع تمرین";
        };
        toggleButton.addEventListener("click", () => {
            if (isRunning) {
                pause();
                return;
            }
            if (elapsed >= duration) return;
            isRunning = true;
            toggleButton.textContent = "مکث";
            showPhase();
            interval = window.setInterval(() => {
                elapsed += 1;
                phaseElapsed += 1;
                remaining.textContent = faNumber(Math.max(0, duration - elapsed));
                updateProgress();
                if (phaseElapsed >= phases[phaseIndex].seconds) {
                    phaseElapsed = 0;
                    phaseIndex = (phaseIndex + 1) % phases.length;
                }
                showPhase();
                if (elapsed >= duration) {
                    window.clearInterval(interval);
                    interval = null;
                    label.textContent = "زمان تمرینت تمام شد؛ هر زمان خواستی می‌توانی پایان را ثبت کنی.";
                    isRunning = false;
                    toggleButton.disabled = true;
                    toggleButton.textContent = "تمرین کامل شد";
                }
            }, 1000);
        });
    });

    document.querySelectorAll("form").forEach((form) => {
        form.addEventListener("submit", () => {
            if (!form.reportValidity()) return;
            const button = form.querySelector("button[type=submit], button:not([type])");
            if (!button || button.disabled) return;
            button.disabled = true;
            button.setAttribute("aria-busy", "true");
            const label = button.dataset.loadingLabel || "در حال انجام…";
            button.innerHTML = `<span class="loading-spinner" aria-hidden="true"></span><span>${label}</span>`;
        });
    });

    document.querySelectorAll(".raha-toast").forEach((toast) => {
        const dismiss = () => toast.remove();
        toast.querySelector(".raha-toast-close")?.addEventListener("click", dismiss);
        window.setTimeout(dismiss, 6000);
    });

    const menuButton = document.getElementById("mobileMenuButton");
    const menuCloseButton = document.getElementById("mobileMenuClose");
    const mobileMenu = document.getElementById("mobileMenu");
    const menuOverlay = document.getElementById("mobileMenuOverlay");

    if (!menuButton || !menuCloseButton || !mobileMenu || !menuOverlay) {
        return;
    }

    function openMenu() {
        mobileMenu.classList.remove("translate-x-full");
        menuOverlay.classList.remove("hidden");

        requestAnimationFrame(() => {
            menuOverlay.classList.remove("opacity-0");
        });

        menuButton.setAttribute("aria-expanded", "true");
        mobileMenu.setAttribute("aria-hidden", "false");

        document.body.classList.add("overflow-hidden");
    }

    function closeMenu() {
        mobileMenu.classList.add("translate-x-full");
        menuOverlay.classList.add("opacity-0");

        menuButton.setAttribute("aria-expanded", "false");
        mobileMenu.setAttribute("aria-hidden", "true");

        document.body.classList.remove("overflow-hidden");

        setTimeout(() => {
            menuOverlay.classList.add("hidden");
        }, 300);
    }

    menuButton.addEventListener("click", openMenu);

    menuCloseButton.addEventListener("click", closeMenu);

    menuOverlay.addEventListener("click", closeMenu);

    mobileMenu.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", closeMenu);
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            closeMenu();
        }
    });

});
