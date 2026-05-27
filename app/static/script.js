let token = localStorage.getItem("token");
let userName = localStorage.getItem("userName");

const LANG_NAMES = {
    en: "English", fr: "French", de: "German", es: "Spanish",
    hi: "Hindi", bn: "Bengali", ar: "Arabic", zh: "Chinese",
    ru: "Russian", pt: "Portuguese", ja: "Japanese", ko: "Korean",
    it: "Italian", tr: "Turkish", nl: "Dutch", pl: "Polish",
    sv: "Swedish", cs: "Czech", ro: "Romanian", hu: "Hungarian",
    el: "Greek", uk: "Ukrainian", he: "Hebrew", fa: "Persian",
    ur: "Urdu", vi: "Vietnamese", th: "Thai", id: "Indonesian",
    ms: "Malay", fi: "Finnish", da: "Danish", nb: "Norwegian",
    bg: "Bulgarian", sk: "Slovak", sl: "Slovenian", hr: "Croatian",
    sq: "Albanian", et: "Estonian", lv: "Latvian", lt: "Lithuanian",
    tl: "Filipino", az: "Azerbaijani", ky: "Kyrgyz", eu: "Basque",
    gl: "Galician", ca: "Catalan", ga: "Irish", eo: "Esperanto",
    zt: "Chinese (Traditional)", pb: "Portuguese (Brazil)"
};

async function loadLanguages() {
    try {
        const res = await fetch("/languages");
        const data = await res.json();

        const sources = new Set();
        const targets = new Set();
        data.available_pairs.forEach(p => { sources.add(p.from); targets.add(p.to); });

        const srcSelect = document.getElementById("source-lang");
        const tgtSelect = document.getElementById("target-lang");

        srcSelect.innerHTML = '<option value="auto">Auto Detect</option>';
        [...sources].sort().forEach(code => {
            srcSelect.innerHTML += `<option value="${code}">${LANG_NAMES[code] || code}</option>`;
        });

        tgtSelect.innerHTML = "";
        [...targets].sort().forEach(code => {
            tgtSelect.innerHTML += `<option value="${code}">${LANG_NAMES[code] || code}</option>`;
        });
    } catch (e) {
        console.error("Could not load languages", e);
    }
}

function showPage(name) {
    document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
    document.getElementById("page-" + name).classList.add("active");
    if (name === "history") loadHistory();
}

function showMsg(elementId, message, type) {
    document.getElementById(elementId).innerHTML =
        `<div class="alert alert-${type} py-2">${message}</div>`;
}

function updateNav() {
    if (token) {
        document.getElementById("btn-login").classList.add("d-none");
        document.getElementById("btn-register").classList.add("d-none");
        document.getElementById("btn-logout").classList.remove("d-none");
        document.getElementById("btn-translate").classList.remove("d-none");
        document.getElementById("btn-history").classList.remove("d-none");
        document.getElementById("user-info").textContent = "Hi, " + (userName || "User");
        showPage("translate");
    }
}

async function register() {
    const name = document.getElementById("reg-name").value.trim();
    const email = document.getElementById("reg-email").value.trim();
    const password = document.getElementById("reg-password").value;

    if (!name || !email || !password) {
        showMsg("register-msg", "All fields are required.", "danger");
        return;
    }

    const res = await fetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password })
    });
    const data = await res.json();

    if (res.ok) {
        showMsg("register-msg", "Account created! Please login.", "success");
        setTimeout(() => showPage("login"), 1500);
    } else {
        showMsg("register-msg", data.error, "danger");
    }
}

async function login() {
    const email = document.getElementById("login-email").value.trim();
    const password = document.getElementById("login-password").value;

    if (!email || !password) {
        showMsg("login-msg", "Email and password are required.", "danger");
        return;
    }

    const res = await fetch("/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });
    const data = await res.json();

    if (res.ok) {
        token = data.token;
        userName = data.user.name;
        localStorage.setItem("token", token);
        localStorage.setItem("userName", userName);
        updateNav();
    } else {
        showMsg("login-msg", data.error, "danger");
    }
}

async function translateText() {
    const text = document.getElementById("source-text").value.trim();
    const sourceLang = document.getElementById("source-lang").value;
    const targetLang = document.getElementById("target-lang").value;

    if (!text) {
        showMsg("translate-msg", "Please enter some text to translate.", "danger");
        return;
    }

    document.getElementById("translate-result").style.display = "none";
    showMsg("translate-msg", "Translating...", "info");

    const res = await fetch("/translate", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
        },
        body: JSON.stringify({
            text: text,
            source_language: sourceLang,
            target_language: targetLang
        })
    });
    const data = await res.json();

    if (res.ok) {
        document.getElementById("translate-msg").innerHTML = "";
        document.getElementById("result-text").textContent = data.translated_text;
        document.getElementById("result-meta").textContent =
            `${data.char_count} characters · ${data.processing_time_ms}ms · ${data.source_language} → ${data.target_language}`;
        document.getElementById("translate-result").style.display = "block";
    } else {
        showMsg("translate-msg", data.error, "danger");
    }
}

async function loadHistory() {
    const res = await fetch("/history", {
        headers: { "Authorization": "Bearer " + token }
    });
    const data = await res.json();
    const list = document.getElementById("history-list");

    if (!res.ok) {
        showMsg("history-msg", data.error, "danger");
        return;
    }

    if (data.translations.length === 0) {
        list.innerHTML = `<div class="text-center text-muted py-5">
            <i class="bi bi-inbox fs-1"></i>
            <p class="mt-2">No translations yet.</p>
        </div>`;
        return;
    }

    list.innerHTML = data.translations.map(t => `
        <div class="card shadow-sm mb-3" id="record-${t.id}">
            <div class="card-body">
                <div class="text-muted small mb-1">
                    ${t.source_language} → ${t.target_language}
                    <span class="ms-2 badge bg-${t.status === 'success' ? 'success' : 'danger'}">${t.status}</span>
                </div>
                <div class="mb-1"><span class="text-muted">Original:</span> ${t.source_text}</div>
                <div class="fw-semibold"><span class="text-muted">Translated:</span> ${t.translated_text || 'N/A'}</div>
                <div class="d-flex justify-content-between align-items-center mt-2">
                    <small class="text-muted">${new Date(t.created_at).toLocaleString()}</small>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteRecord(${t.id})">
                        <i class="bi bi-trash"></i> Delete
                    </button>
                </div>
            </div>
        </div>
    `).join("");
}

async function deleteRecord(id) {
    if (!confirm("Delete this translation?")) return;

    const res = await fetch("/history/" + id, {
        method: "DELETE",
        headers: { "Authorization": "Bearer " + token }
    });

    if (res.ok) {
        document.getElementById("record-" + id).remove();
    } else {
        alert("Could not delete.");
    }
}

function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("userName");
    location.reload();
}

if (token) updateNav();
loadLanguages();
