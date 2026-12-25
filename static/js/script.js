
const pdfInput = document.getElementById("pdfFile");
const fileName = document.getElementById("fileName");
const uploadForm = document.getElementById("uploadForm");

if (pdfInput) {

    pdfInput.addEventListener("change", function () {

        const file = this.files[0];

        if (!file) {
            fileName.textContent = "";
            return;
        }

        if (!file.name.toLowerCase().endsWith(".pdf")) {

            alert("Please select a PDF file.");

            this.value = "";
            fileName.textContent = "";

            return;
        }

        if (file.size > 50 * 1024 * 1024) {

            alert("File size must not exceed 50 MB.");

            this.value = "";
            fileName.textContent = "";

            return;
        }

        fileName.textContent =
            "Selected File: " + file.name;

    });

}

if (uploadForm) {

    uploadForm.addEventListener("submit", function (event) {

        if (!pdfInput.files.length) {

            event.preventDefault();

            alert("Please select a PDF file.");

        }

    });

}
