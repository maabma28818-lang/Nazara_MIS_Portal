// Lightweight client-side enhancements for the Nazara MIS portal.

document.addEventListener("DOMContentLoaded", () => {
    console.log("Nazara Enterprise MIS loaded.");

    // Basic Bootstrap validation wiring for forms using `needs-validation`.
    const forms = document.querySelectorAll(".needs-validation");
    Array.prototype.slice.call(forms).forEach((form) => {
        form.addEventListener(
            "submit",
            (event) => {
                if (!form.checkValidity()) {
                    event.preventDefault();
                    event.stopPropagation();
                }
                form.classList.add("was-validated");
            },
            false
        );
    });

    // BRSR report toast for the Acquisition & Compliance page.
    const brsrButton = document.querySelector("[data-action='generate-brsr']");
    if (brsrButton && window.bootstrap) {
        brsrButton.addEventListener("click", () => {
            const toastEl = document.getElementById("brsrToast");
            if (toastEl) {
                const toast = new bootstrap.Toast(toastEl);
                toast.show();
            }
        });
    }
});
