document.addEventListener("DOMContentLoaded", () => {
    const textarea = document.getElementById("text");
    const charCount = document.getElementById("charCount");
    const wordCount = document.getElementById("wordCount");
    const estDuration = document.getElementById("estDuration");
    const clearBtn = document.getElementById("clearBtn");
    const textFileInput = document.getElementById("textFile");
    const rateSlider = document.getElementById("rateSlider");
    const rateValue = document.getElementById("rateValue");
    const pitchSlider = document.getElementById("pitchSlider");
    const pitchValue = document.getElementById("pitchValue");
    const ttsForm = document.getElementById("ttsForm");
    const submitBtn = document.getElementById("submitBtn");
    const audioPlayer = document.getElementById("audioPlayer");
    const equalizer = document.getElementById("equalizer");
    const presetButtons = document.querySelectorAll(".chip-btn");

    const maxLength = parseInt(textarea.getAttribute("maxlength"), 10) || 2000;

    function updateStats() {
        const value = textarea.value;
        const chars = value.length;
        const words = value.trim() ? value.trim().split(/\s+/).length : 0;
        const seconds = Math.max(0, Math.round(words / 2.5));

        charCount.textContent = `${chars} / ${maxLength} chars`;
        wordCount.textContent = `${words} ${words === 1 ? "word" : "words"}`;
        estDuration.textContent = `~${seconds} sec audio`;
    }

    updateStats();
    textarea.addEventListener("input", updateStats);

    clearBtn.addEventListener("click", () => {
        textarea.value = "";
        textFileInput.value = "";
        updateStats();
        textarea.focus();
    });

    textFileInput.addEventListener("change", (event) => {
        const file = event.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = (e) => {
            textarea.value = (e.target.result || "").slice(0, maxLength);
            updateStats();
        };
        reader.readAsText(file);
    });

    presetButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
            const sampleText = btn.getAttribute("data-text");
            const sampleAccent = btn.getAttribute("data-accent");
            textarea.value = sampleText;
            updateStats();

            const radio = document.getElementById(`accent-${sampleAccent}`);
            if (radio) radio.checked = true;
        });
    });

    rateSlider.addEventListener("input", () => {
        const val = parseInt(rateSlider.value, 10);
        rateValue.textContent = `${val >= 0 ? "+" : ""}${val}%`;
    });

    pitchSlider.addEventListener("input", () => {
        const val = parseInt(pitchSlider.value, 10);
        pitchValue.textContent = `${val >= 0 ? "+" : ""}${val}Hz`;
    });

    ttsForm.addEventListener("submit", () => {
        if (!textarea.value.trim()) return;
        submitBtn.classList.add("loading");
        submitBtn.disabled = true;
        submitBtn.querySelector(".btn-text").textContent = "Synthesizing Speech...";
    });

    if (audioPlayer && equalizer) {
        audioPlayer.addEventListener("play", () => equalizer.classList.add("playing"));
        audioPlayer.addEventListener("pause", () => equalizer.classList.remove("playing"));
        audioPlayer.addEventListener("ended", () => equalizer.classList.remove("playing"));
    }

    // --------------------------------------------------------
    // Interactive Mouse Hover Effects (Spotlight + Magnetic CTA)
    // --------------------------------------------------------
    const cursorGlow = document.getElementById("cursorGlow");
    const glassCard = document.getElementById("glassCard");
    const spotlightCards = document.querySelectorAll(".spotlight-card");

    if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
        // 1. Smooth ambient spotlight following cursor across the viewport
        let targetX = window.innerWidth / 2;
        let targetY = window.innerHeight / 2;
        let currentX = targetX;
        let currentY = targetY;

        document.addEventListener("mousemove", (e) => {
            document.body.classList.add("mouse-active");
            targetX = e.clientX;
            targetY = e.clientY;

            // Update glass card internal spotlight position
            if (glassCard) {
                const rect = glassCard.getBoundingClientRect();
                glassCard.style.setProperty("--mouse-x", `${e.clientX - rect.left}px`);
                glassCard.style.setProperty("--mouse-y", `${e.clientY - rect.top}px`);
            }
        });

        document.addEventListener("mouseleave", () => {
            document.body.classList.remove("mouse-active");
        });

        function animateCursorGlow() {
            currentX += (targetX - currentX) * 0.14;
            currentY += (targetY - currentY) * 0.14;
            if (cursorGlow) {
                cursorGlow.style.left = `${currentX}px`;
                cursorGlow.style.top = `${currentY}px`;
            }
            requestAnimationFrame(animateCursorGlow);
        }
        requestAnimationFrame(animateCursorGlow);

        // 2. Local radial glow on accent pills, control boxes & audio panel
        spotlightCards.forEach((card) => {
            card.addEventListener("mousemove", (e) => {
                const rect = card.getBoundingClientRect();
                card.style.setProperty("--card-x", `${e.clientX - rect.left}px`);
                card.style.setProperty("--card-y", `${e.clientY - rect.top}px`);
            });
        });

        // 3. Subtle magnetic pull on the primary "Convert to Speech" button
        if (submitBtn) {
            submitBtn.addEventListener("mousemove", (e) => {
                if (submitBtn.disabled) return;
                const rect = submitBtn.getBoundingClientRect();
                const offsetX = (e.clientX - rect.left - rect.width / 2) * 0.04;
                const offsetY = (e.clientY - rect.top - rect.height / 2) * 0.12;
                submitBtn.style.transform = `translate(${offsetX}px, ${offsetY - 2}px)`;
            });

            submitBtn.addEventListener("mouseleave", () => {
                submitBtn.style.transform = "";
            });
        }
    }
});
