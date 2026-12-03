
const documentInput = document.getElementById("document");
const fileName = document.getElementById("fileName");
const fileInfo = document.getElementById("fileInfo");
const preview = document.getElementById("preview");

const analyzeBtn = document.getElementById("analyzeBtn");
const removeBtn = document.getElementById("removeBtn");
const message = document.getElementById("message");

const processed = document.getElementById("processed");
const pending = document.getElementById("pending");

const uploadCheck = document.getElementById("uploadCheck");
const formatCheck = document.getElementById("formatCheck");
const documentType = document.getElementById("documentType");

let selectedFile = null;
let previewURL = null;
let analyzedCount = 0;

const allowedTypes = [
    "image/jpeg",
    "image/png",
    "application/pdf"
];

// SELECT DOCUMENT
documentInput.addEventListener("change", function () {

    const file = this.files[0];

    if (!file) return;

    // Check file type
    if (!allowedTypes.includes(file.type)) {
        message.textContent = "Invalid file format. Select JPG, PNG or PDF.";
        message.style.color = "#ff8888";
        this.value = "";
        return;
    }

    // Check file size (10 MB)
    if (file.size > 10 * 1024 * 1024) {
        message.textContent = "File size must be below 10 MB.";
        message.style.color = "#ff8888";
        this.value = "";
        return;
    }

    // Remove previous preview URL
    if (previewURL) {
        URL.revokeObjectURL(previewURL);
    }

    selectedFile = file;

    previewURL = URL.createObjectURL(file);

    fileName.textContent = file.name;

    fileInfo.textContent =
        "File size: " + (file.size / 1024 / 1024).toFixed(2) + " MB";

    documentType.textContent = file.type === "application/pdf"
        ? "PDF Document"
        : "Image Document";

    // Show image or PDF preview
    preview.innerHTML = "";

    if (file.type.startsWith("image/")) {

        const image = document.createElement("img");

        image.src = previewURL;
        image.alt = "Uploaded document preview";

        preview.appendChild(image);

    } else {

        const pdfMessage = document.createElement("p");

        pdfMessage.textContent = "PDF selected: " + file.name;

        preview.appendChild(pdfMessage);
    }

    uploadCheck.textContent = "Selected";
    uploadCheck.style.color = "#39d9b7";

    formatCheck.textContent = "Valid";
    formatCheck.style.color = "#39d9b7";

    message.textContent = "Document selected successfully.";
    message.style.color = "#39d9b7";

    removeBtn.hidden = false;

    analyzeBtn.disabled = false;

    // Update session counters
    processed.textContent = ++analyzedCount;
    pending.textContent = analyzedCount;

});


// REMOVE DOCUMENT
removeBtn.addEventListener("click", function () {

    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }

    selectedFile = null;

    documentInput.value = "";

    fileName.textContent = "No document selected";

    fileInfo.textContent = "No document selected";

    preview.innerHTML =
        "<p>Document preview will appear here</p>";

    documentType.textContent = "Not selected";

    uploadCheck.textContent = "Pending";
    formatCheck.textContent = "Pending";

    message.textContent = "Document removed.";

    removeBtn.hidden = true;

    analyzeBtn.disabled = false;

});



// ANALYZE DOCUMENT
analyzeBtn.addEventListener("click", async function () {

    if (!selectedFile) {
        message.textContent = "Please upload a document first.";
        message.style.color = "#ff8888";
        return;
    }

    analyzeBtn.disabled = true;
    message.textContent = "Uploading document...";
    message.style.color = "#39d9b7";

    const ocrText = document.getElementById("ocrText");

    try {

        // STEP 1: Upload document
        const formData = new FormData();
        formData.append("file", selectedFile);

        const uploadResponse = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const uploadResult = await uploadResponse.json();

        if (!uploadResponse.ok) {
            throw new Error(uploadResult.message || "Upload failed");
        }

        message.textContent = "Document uploaded. Extracting text...";

        // STEP 2: Extract OCR text
        const extractResponse = await fetch("/extract", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                file_id: uploadResult.file_id
            })
        });

        const extractResult = await extractResponse.json();

        if (!extractResponse.ok) {
            throw new Error(extractResult.message || "Text extraction failed");
        }

        // STEP 3: Display extracted text
        ocrText.textContent =
            extractResult.extracted_text || "No readable text found.";

        message.textContent = "Document uploaded and OCR completed successfully.";
        message.style.color = "#39d9b7";

    } catch (error) {

        message.textContent = error.message;
        message.style.color = "#ff8888";

        console.error("Document analysis error:", error);

    } finally {

        analyzeBtn.disabled = false;

    }

});
