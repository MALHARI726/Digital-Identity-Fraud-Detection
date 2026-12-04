
// ======================================
// VERIDEX - SHARED JAVASCRIPT
// ======================================

const STORAGE_KEY = "veridexRecords";

function getRecords() {
    try {
        const records = JSON.parse(
            localStorage.getItem(STORAGE_KEY) || "[]"
        );
        return Array.isArray(records) ? records : [];
    } catch {
        return [];
    }
}

function saveRecords(records) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(records));
}

function addActivity(name, status = "Pending") {
    const records = getRecords();

    records.push({
        id: Date.now().toString(),
        name: name,
        status: status,
        date: new Date().toLocaleString(),
        activity: "Document uploaded"
    });

    saveRecords(records);
}

// ======================================
// DASHBOARD
// ======================================

function loadDashboard() {
    const records = getRecords();

    const counts = {
        processed: records.length,
        verified: records.filter(r => r.status === "Verified").length,
        flagged: records.filter(r => r.status === "Flagged").length,
        pending: records.filter(r => r.status === "Pending").length
    };

    Object.keys(counts).forEach(id => {
        const element = document.getElementById(id);
        if (element) element.textContent = counts[id];
    });

    const activity = document.getElementById("dashboardActivity");

    if (activity) {
        activity.replaceChildren();

        if (records.length === 0) {
            activity.textContent = "No activity recorded yet.";
        } else {
            records.slice(-5).reverse().forEach(record => {
                const item = document.createElement("div");
                item.className = "data-item";

                const name = document.createElement("span");
                name.textContent = record.name;

                const status = document.createElement("strong");
                status.textContent = record.status;

                item.append(name, status);
                activity.appendChild(item);
            });
        }
    }
}

// ======================================
// KYC DOCUMENT UPLOAD
// ======================================

let selectedKycFile = null;
let kycPreviewURL = null;

function loadKYC() {
    const input = document.getElementById("kycFile");

    if (!input) return;

    const preview = document.getElementById("kycPreview");
    const fileName = document.getElementById("kycFileName");
    const message = document.getElementById("kycMessage");
    const saveButton = document.getElementById("saveDocument");
    const removeButton = document.getElementById("removeDocument");

    const typeElement = document.getElementById("kycType");
    const fileCheck = document.getElementById("fileCheck");
    const formatCheck = document.getElementById("formatCheck");
    const sizeCheck = document.getElementById("sizeCheck");

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "application/pdf"
    ];

    input.addEventListener("change", function () {
        const file = input.files[0];

        if (!file) return;

        if (!allowedTypes.includes(file.type)) {
            message.textContent = "Invalid format. Select JPG, PNG or PDF.";
            selectedKycFile = null;
            saveButton.disabled = true;
            input.value = "";
            return;
        }

        if (file.size > 10 * 1024 * 1024) {
            message.textContent = "File must be smaller than 10 MB.";
            selectedKycFile = null;
            saveButton.disabled = true;
            input.value = "";
            return;
        }

        if (file.size === 0) {
            message.textContent = "The selected file is empty.";
            selectedKycFile = null;
            saveButton.disabled = true;
            input.value = "";
            return;
        }

        if (kycPreviewURL) {
            URL.revokeObjectURL(kycPreviewURL);
        }

        selectedKycFile = file;
        kycPreviewURL = URL.createObjectURL(file);

        fileName.textContent = file.name;

        typeElement.textContent =
            file.type === "application/pdf"
                ? "PDF Document"
                : "Image Document";

        preview.replaceChildren();

        if (file.type.startsWith("image/")) {
            const image = document.createElement("img");
            image.src = kycPreviewURL;
            image.alt = "Document preview";
            preview.appendChild(image);
        } else {
            preview.textContent = "PDF selected: " + file.name;
        }

        fileCheck.textContent = "File selection: Complete";
        formatCheck.textContent = "File format: Valid";
        sizeCheck.textContent = "File size: Valid";

        message.textContent = "Document selected successfully.";
        saveButton.disabled = false;
        removeButton.hidden = false;
    });

    removeButton.addEventListener("click", function () {
        selectedKycFile = null;
        input.value = "";

        if (kycPreviewURL) {
            URL.revokeObjectURL(kycPreviewURL);
            kycPreviewURL = null;
        }

        preview.textContent = "Document preview will appear here";
        fileName.textContent = "No document selected";
        typeElement.textContent = "Not selected";

        fileCheck.textContent = "File selection: Pending";
        formatCheck.textContent = "File format: Pending";
        sizeCheck.textContent = "File size: Pending";

        message.textContent = "Document removed.";
        saveButton.disabled = true;
        removeButton.hidden = true;
    });

    saveButton.addEventListener("click", function () {
        if (!selectedKycFile) return;

        addActivity(selectedKycFile.name);

        message.textContent =
            "Demo record saved. Actual OCR requires backend integration.";

        message.style.color = "#39d9b7";

        saveButton.disabled = true;
        selectedKycFile = null;
        input.value = "";

        if (kycPreviewURL) {
            URL.revokeObjectURL(kycPreviewURL);
            kycPreviewURL = null;
        }

        preview.textContent = "Document submitted.";
        fileName.textContent = "Record saved";
        removeButton.hidden = true;
    });
}

// ======================================
// DOCUMENT MANAGEMENT
// ======================================

function loadDocuments() {
    const table = document.getElementById("documentTable");

    if (!table) return;

    const records = getRecords();

    const counts = {
        docTotal: records.length,
        docPending: records.filter(r => r.status === "Pending").length,
        docVerified: records.filter(r => r.status === "Verified").length,
        docFlagged: records.filter(r => r.status === "Flagged").length
    };

    Object.entries(counts).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) element.textContent = value;
    });

    table.replaceChildren();

    if (records.length === 0) {
        const row = table.insertRow();
        const cell = row.insertCell();
        cell.colSpan = 4;
        cell.textContent = "No documents uploaded yet.";
        return;
    }

    records.forEach(record => {
        const row = table.insertRow();

        const values = [
            record.name,
            record.name.split(".").pop().toUpperCase(),
            record.date,
            record.status
        ];

        values.forEach((value, index) => {
            const cell = row.insertCell();
            cell.textContent = value;

            if (index === 3) {
                cell.className = "status-" + record.status.toLowerCase();
            }
        });
    });
}

// ======================================
// DEEPFAKE DEMO INTERFACE
// ======================================

function loadDeepfake() {
    const input = document.getElementById("deepfakeFile");

    if (!input) return;

    const preview = document.getElementById("deepfakePreview");
    const message = document.getElementById("deepfakeMessage");
    const button = document.getElementById("deepfakeButton");

    let imageURL = null;

    input.addEventListener("change", function () {
        const file = input.files[0];

        if (!file) return;

        if (!["image/jpeg", "image/png"].includes(file.type)) {
            message.textContent = "Please select a JPG or PNG image.";
            input.value = "";
            return;
        }

        if (file.size > 10 * 1024 * 1024) {
            message.textContent = "Image must be smaller than 10 MB.";
            input.value = "";
            return;
        }

        if (imageURL) URL.revokeObjectURL(imageURL);

        imageURL = URL.createObjectURL(file);

        const image = document.createElement("img");
        image.src = imageURL;
        image.alt = "Selected image preview";

        preview.replaceChildren(image);

        message.textContent = "Image selected. Detection model not connected.";
    });

    button.addEventListener("click", function () {
        if (!input.files.length) {
            message.textContent = "Please select an image first.";
            return;
        }

        message.textContent =
            "Image ready. Connect the trained detection model to perform analysis.";
    });
}

// ======================================
// FRAUD ANALYSIS
// ======================================

function loadFraud() {
    const records = getRecords();

    const counts = {
        fraudTotal: records.length,
        fraudPending: records.filter(r => r.status === "Pending").length,
        fraudVerified: records.filter(r => r.status === "Verified").length,
        fraudFlagged: records.filter(r => r.status === "Flagged").length
    };

    Object.entries(counts).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) element.textContent = value;
    });
}

// ======================================
// AUDIT TRAIL
// ======================================

function loadAudit() {
    const table = document.getElementById("auditTable");

    if (!table) return;

    const records = getRecords();

    document.getElementById("auditTotal").textContent =
        records.length;

    document.getElementById("auditPending").textContent =
        records.filter(r => r.status === "Pending").length;

    table.replaceChildren();

    if (records.length === 0) {
        const row = table.insertRow();
        const cell = row.insertCell();

        cell.colSpan = 4;
        cell.textContent = "No activity recorded yet.";
        return;
    }

    records.forEach(record => {
        const row = table.insertRow();

        [
            record.name,
            record.activity || "Document uploaded",
            record.date,
            record.status
        ].forEach((value, index) => {
            const cell = row.insertCell();
            cell.textContent = value;

            if (index === 3) {
                cell.className = "status-" + record.status.toLowerCase();
            }
        });
    });
}

// ======================================
// PAGE INITIALIZATION
// ======================================

document.addEventListener("DOMContentLoaded", function () {

    const currentPage =
        window.location.pathname.split("/").pop() || "index.html";

    document.querySelectorAll(".sidebar nav a").forEach(link => {
        link.classList.toggle(
            "active",
            link.getAttribute("href") === currentPage
        );
    });

    loadDashboard();
    loadKYC();
    loadDocuments();
    loadDeepfake();
    loadFraud();
    loadAudit();

});
