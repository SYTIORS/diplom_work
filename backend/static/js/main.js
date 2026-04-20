document.addEventListener("DOMContentLoaded", function () {
    const appShell = document.getElementById("appShell");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const messageCloseButtons = document.querySelectorAll(".message__close");
    const messages = document.querySelectorAll(".message");

    function isMobile() {
        return window.innerWidth <= 992;
    }

    function applyStoredSidebarState() {
        const savedState = localStorage.getItem("sidebarCollapsed");

        if (!appShell) {
            return;
        }

        if (isMobile()) {
            appShell.classList.remove("is-collapsed");
            return;
        }

        if (savedState === "1") {
            appShell.classList.add("is-collapsed");
        } else {
            appShell.classList.remove("is-collapsed");
        }
    }

    if (sidebarToggle && appShell) {
        sidebarToggle.addEventListener("click", function () {
            if (isMobile()) {
                appShell.classList.toggle("is-mobile-open");
                return;
            }

            appShell.classList.toggle("is-collapsed");

            if (appShell.classList.contains("is-collapsed")) {
                localStorage.setItem("sidebarCollapsed", "1");
            } else {
                localStorage.setItem("sidebarCollapsed", "0");
            }
        });
    }

    document.addEventListener("click", function (event) {
        if (!isMobile() || !appShell) {
            return;
        }

        const sidebar = document.getElementById("sidebar");
        const clickedInsideSidebar = sidebar && sidebar.contains(event.target);
        const clickedToggle = sidebarToggle && sidebarToggle.contains(event.target);

        if (!clickedInsideSidebar && !clickedToggle) {
            appShell.classList.remove("is-mobile-open");
        }
    });

    window.addEventListener("resize", function () {
        applyStoredSidebarState();

        if (!isMobile() && appShell) {
            appShell.classList.remove("is-mobile-open");
        }
    });

    applyStoredSidebarState();

    messageCloseButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            const message = button.closest(".message");
            if (message) {
                message.remove();
            }
        });
    });

    messages.forEach(function (message) {
        setTimeout(function () {
            if (message && message.parentNode) {
                message.remove();
            }
        }, 5000);
    });

    const dangerForms = document.querySelectorAll("form[data-confirm]");
    dangerForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const text = form.getAttribute("data-confirm") || "Подтвердить действие?";
            const isConfirmed = window.confirm(text);

            if (!isConfirmed) {
                event.preventDefault();
            }
        });
    });
});