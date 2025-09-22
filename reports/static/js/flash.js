document.addEventListener("DOMContentLoaded", () => {
    const flashMessages = document.querySelectorAll(".flash-message");

    flashMessages.forEach((msg) => {
        // Close button click
        const closeBtn = msg.querySelector(".btn-close");
        if (closeBtn) {
            closeBtn.addEventListener("click", () => {
                msg.style.animation = "fadeOut 0.5s forwards";
                setTimeout(() => msg.remove(), 500);
            });
        }

        // Auto-dismiss after 10 seconds
        setTimeout(() => {
            if (msg) {
                msg.style.animation = "fadeOut 0.5s forwards";
                setTimeout(() => msg.remove(), 500);
            }
        }, 10000);
    });
});
