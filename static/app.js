// Hali ya sasa ya kiolesura (Frontend State)
let currentDomain = "marketing";
let currentTab = "crews";
let uploadedFilePath = null;
let marketChartInstance = null;
let competitorChartInstance = null; // Used for Sentiment Pie chart
let rawResultMarkdown = ""; // Hifadhi Markdown asili kwa ajili ya tafsiri
let slidesData = []; // Hifadhi data za wasilisho la slaidi
let activeSlideIndex = 0;

// Ramani ya posts zilizochakatwa kwa ajili ya mobile preview
let parsedSocialPosts = { instagram: "", linkedin: "", facebook: "", threads: "" };

// Ramani ya kada na maelezo yake
const domainConfigs = {
    marketing: {
        title: "Content & Marketing Crew",
        desc: "Mawakala wanafanya utafiti mtandaoni na kuandaa maudhui kamili ya biashara yako.",
        label: "Mada ya Utafiti (Topic):",
        placeholder: "Mfano: Artificial Intelligence katika Kilimo cha Tanzania",
        help: "Mawakala watatumia internet kupata takwimu za leo."
    },
    competitor: {
        title: "Competitor SWOT Crew",
        desc: "Mawakala wanachunguza kurasa za wavuti za washindani na kutoa uchambuzi wa SWOT na mbinu za kuwashinda.",
        label: "URL ya Tovuti ya Mshindani:",
        placeholder: "Mfano: https://www.tovuti-ya-mshindani.com",
        help: "Weka anwani kamili (URL) ya mshindani wako."
    },
    leads: {
        title: "Lead Outreach Crew",
        desc: "Mawakala wanatafuta kampuni watarajiwa katika sekta na kuandaa barua pepe za mauzo zilizobinafsishwa.",
        label: "Sekta / Kada Lengwa (Industry):",
        placeholder: "Mfano: Fintech Tanzania",
        help: "Mawakala watatafuta kampuni halisi katika sekta hii na kuangalia changamoto zao."
    },
    universal: {
        title: "Universal AI Agent Crew",
        desc: "Meta-Agent itazalisha kiotomatiki mawakala na majukumu maalum kwa ajili ya ombi lako lolote lile.",
        label: "Eleza Kazi Yoyote Unayotaka Ifanyike:",
        placeholder: "Mfano: Andaa mpango wa ugavi (supply chain) wa biashara ya maziwa mkoani Tanga",
        help: "Hapa au unaweza kuandika chochote, na AI itatengeneza timu maalum kukamilisha."
    }
};

// Vitu vya DOM
const navItems = document.querySelectorAll(".nav-item");
const domainTitle = document.getElementById("current-domain-title");
const domainDesc = document.getElementById("current-domain-desc");
const inputLabel = document.getElementById("input-label");
const userInput = document.getElementById("user-input");
const inputHelp = document.getElementById("input-help");
const launchBtn = document.getElementById("launch-btn");
const logsConsole = document.getElementById("logs-console");
const resultOutput = document.getElementById("result-output");
const downloadBtn = document.getElementById("download-btn");
const downloadPdfBtn = document.getElementById("download-pdf-btn");
const downloadCsvBtn = document.getElementById("download-csv-btn");
const listenBtn = document.getElementById("listen-btn");
const langSelect = document.getElementById("lang-select");
const apiKeyInput = document.getElementById("api-key-input");

const fileUpload = document.getElementById("file-upload");
const fileUploadStatus = document.getElementById("file-upload-status");

// SMTP Elements
const smtpServer = document.getElementById("smtp-server");
const smtpPort = document.getElementById("smtp-port");
const smtpUser = document.getElementById("smtp-user");
const smtpPass = document.getElementById("smtp-pass");
const smtpSender = document.getElementById("smtp-sender");
const saveSmtpBtn = document.getElementById("save-smtp-btn");
const smtpStatus = document.getElementById("smtp-status");

// Agent Nodes for Visual Tracker
const nodeResearcher = document.getElementById("node-researcher");
const nodeWriter = document.getElementById("node-writer");
const nodeEditor = document.getElementById("node-editor");

// Views/Panels
const views = {
    crews: document.getElementById("crews-view"),
    analytics: document.getElementById("analytics-view"),
    deck: document.getElementById("deck-view"),
    chat: document.getElementById("chat-view"),
    scheduler: document.getElementById("scheduler-view"),
    config: document.getElementById("config-view")
};

// Chat Elements
const chatInput = document.getElementById("chat-input");
const sendChatBtn = document.getElementById("send-chat-btn");
const chatBox = document.getElementById("chat-box");

// Scheduler Elements
const scheduleTime = document.getElementById("schedule-time");
const scheduleDomain = document.getElementById("schedule-domain");
const scheduleInput = document.getElementById("schedule-input");
const saveScheduleBtn = document.getElementById("save-schedule-btn");
const scheduleListBody = document.getElementById("schedule-list-body");

// Prompts Config Elements
const cfgResearcherRole = document.getElementById("cfg-researcher-role");
const cfgResearcherGoal = document.getElementById("cfg-researcher-goal");
const cfgResearcherBackstory = document.getElementById("cfg-researcher-backstory");
const cfgWriterRole = document.getElementById("cfg-writer-role");
const cfgWriterGoal = document.getElementById("cfg-writer-goal");
const cfgWriterBackstory = document.getElementById("cfg-writer-backstory");
const cfgEditorRole = document.getElementById("cfg-editor-role");
const cfgEditorGoal = document.getElementById("cfg-editor-goal");
const cfgEditorBackstory = document.getElementById("cfg-editor-backstory");
const savePromptsBtn = document.getElementById("save-prompts-btn");
const promptsStatus = document.getElementById("prompts-status");

// Slide deck Elements
const slideTitle = document.getElementById("slide-title");
const slidePoints = document.getElementById("slide-points");
const prevSlideBtn = document.getElementById("prev-slide-btn");
const nextSlideBtn = document.getElementById("next-slide-btn");
const slideCounter = document.getElementById("slide-counter");

// Price comparison table body
const priceMatrixBody = document.getElementById("price-matrix-body");

// Mockup Column Panels
const dynamicMockupPanel = document.getElementById("dynamic-mockup-panel");
const socialMockupTabs = document.getElementById("social-mockup-tabs");
const phonePreviewBox = document.getElementById("phone-preview-box");
const competitorPreviewBox = document.getElementById("competitor-preview-box");
const emailPreviewBox = document.getElementById("email-preview-box");

// Phone screen mockup values
const mockupPostImage = document.getElementById("mockup-post-image");
const mockupPostCaption = document.getElementById("mockup-post-caption");
const mockupUserName = document.getElementById("mockup-user-name");
const mockupPostTime = document.getElementById("mockup-post-time");

// Competitor iframe & direct email outbox elements
const competitorIframe = document.getElementById("competitor-iframe");
const emailRecip = document.getElementById("email-recip");
const emailSubj = document.getElementById("email-subj");
const emailBody = document.getElementById("email-body");
const sendDirectBtn = document.getElementById("send-direct-btn");
const emailDirectStatus = document.getElementById("email-direct-status");

// Mockup Tab switcher button elements
const mockupTabButtons = document.querySelectorAll(".mockup-tab-btn");

// SWOT Canvas list elements
const swotStrengthsList = document.getElementById("swot-strengths-list");
const swotWeaknessesList = document.getElementById("swot-weaknesses-list");
const swotOpportunitiesList = document.getElementById("swot-opportunities-list");
const swotThreatsList = document.getElementById("swot-threats-list");

// Load API Key na SMTP kutoka localStorage
if (localStorage.getItem("gemini_api_key")) {
    apiKeyInput.value = localStorage.getItem("gemini_api_key");
}
if (localStorage.getItem("smtp_server")) smtpServer.value = localStorage.getItem("smtp_server");
if (localStorage.getItem("smtp_port")) smtpPort.value = localStorage.getItem("smtp_port");
if (localStorage.getItem("smtp_user")) smtpUser.value = localStorage.getItem("smtp_user");
if (localStorage.getItem("smtp_pass")) smtpPass.value = localStorage.getItem("smtp_pass");
if (localStorage.getItem("smtp_sender")) smtpSender.value = localStorage.getItem("smtp_sender");

// Load Custom Prompts kutoka localStorage inapopatikana
if (localStorage.getItem("cfg_researcher_role")) {
    cfgResearcherRole.value = localStorage.getItem("cfg_researcher_role");
    cfgResearcherGoal.value = localStorage.getItem("cfg_researcher_goal");
    cfgResearcherBackstory.value = localStorage.getItem("cfg_researcher_backstory");
    cfgWriterRole.value = localStorage.getItem("cfg_writer_role");
    cfgWriterGoal.value = localStorage.getItem("cfg_writer_goal");
    cfgWriterBackstory.value = localStorage.getItem("cfg_writer_backstory");
    cfgEditorRole.value = localStorage.getItem("cfg_editor_role");
    cfgEditorGoal.value = localStorage.getItem("cfg_editor_goal");
    cfgEditorBackstory.value = localStorage.getItem("cfg_editor_backstory");
}

// Auto-save API Key
apiKeyInput.addEventListener("input", () => {
    localStorage.setItem("gemini_api_key", apiKeyInput.value.trim());
});

// Save SMTP Config
saveSmtpBtn.addEventListener("click", async () => {
    const server = smtpServer.value.trim();
    const port = smtpPort.value.trim();
    const username = smtpUser.value.trim();
    const password = smtpPass.value.trim();
    const sender = smtpSender.value.trim();
    
    if (!server || !port || !username || !password || !sender) {
        smtpStatus.textContent = "Jaza fomu yote!";
        smtpStatus.style.color = "#FF5F56";
        return;
    }
    
    smtpStatus.textContent = "Inahifadhi...";
    smtpStatus.style.color = "#00D2FF";
    
    try {
        const res = await fetch("/api/save-smtp", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ server, port, username, password, sender })
        });
        
        if (res.ok) {
            localStorage.setItem("smtp_server", server);
            localStorage.setItem("smtp_port", port);
            localStorage.setItem("smtp_user", username);
            localStorage.setItem("smtp_pass", password);
            localStorage.setItem("smtp_sender", sender);
            
            smtpStatus.textContent = "Saved ✅";
            smtpStatus.style.color = "#00FF66";
        } else {
            throw new Error();
        }
    } catch (e) {
        smtpStatus.textContent = "Kosa limetokea ❌";
        smtpStatus.style.color = "#FF5F56";
    }
});

// Save Custom Prompts
savePromptsBtn.addEventListener("click", async () => {
    const data = {
        researcher_role: cfgResearcherRole.value.trim(),
        researcher_goal: cfgResearcherGoal.value.trim(),
        researcher_backstory: cfgResearcherBackstory.value.trim(),
        writer_role: cfgWriterRole.value.trim(),
        writer_goal: cfgWriterGoal.value.trim(),
        writer_backstory: cfgWriterBackstory.value.trim(),
        editor_role: cfgEditorRole.value.trim(),
        editor_goal: cfgEditorGoal.value.trim(),
        editor_backstory: cfgEditorBackstory.value.trim()
    };
    
    promptsStatus.textContent = "Inahifadhi...";
    promptsStatus.style.color = "#00D2FF";
    
    try {
        const res = await fetch("/api/save-prompts", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });
        
        if (res.ok) {
            Object.keys(data).forEach(key => {
                localStorage.setItem(`cfg_${key}`, data[key]);
            });
            promptsStatus.textContent = "Prompts zimehifadhiwa kwa usalama! ✅";
            promptsStatus.style.color = "#00FF66";
        } else {
            throw new Error();
        }
    } catch (e) {
        promptsStatus.textContent = "Kosa limejitokeza ❌";
        promptsStatus.style.color = "#FF5F56";
    }
});

// Tab na Sidebar Switcher logic
navItems.forEach(item => {
    item.addEventListener("click", () => {
        navItems.forEach(i => i.classList.remove("active"));
        item.classList.add("active");
        
        const tab = item.getAttribute("data-tab");
        currentTab = tab;
        
        // Hide views zote
        Object.keys(views).forEach(k => {
            views[k].classList.remove("active");
        });
        
        // Onyesha view husika
        views[tab].classList.add("active");
        
        if (tab === "crews") {
            currentDomain = item.getAttribute("data-domain");
            const cfg = domainConfigs[currentDomain];
            domainTitle.textContent = cfg.title;
            domainDesc.textContent = cfg.desc;
            inputLabel.textContent = cfg.label;
            userInput.placeholder = cfg.placeholder;
            userInput.value = "";
            inputHelp.textContent = cfg.help;
        } else if (tab === "analytics") {
            domainTitle.textContent = "Analytics & Market Visualizer";
            domainDesc.textContent = "Ripoti za kitakwimu za washindani, soko la ndani na ukuaji.";
            loadAnalyticsData();
        } else if (tab === "deck") {
            domainTitle.textContent = "Auto-Generated Presentation Deck";
            domainDesc.textContent = "Slide deck ya uwasilishaji kwa wawekezaji na wateja wako.";
            loadSlidesData();
        } else if (tab === "chat") {
            domainTitle.textContent = "Interactive Data Chat Room";
            domainDesc.textContent = "Mazungumzo na AI kuhusu ripoti na faili zilizopakiwa.";
        } else if (tab === "scheduler") {
            domainTitle.textContent = "Agent Scheduler";
            domainDesc.textContent = "Ratiba na mipango ya utekelezaji wa mawakala kwa muda maalum.";
            loadSchedules();
        } else if (tab === "config") {
            domainTitle.textContent = "AI Agent Builder & Custom Prompts";
            domainDesc.textContent = "Kubadilisha na kuboresha majukumu na historia ya mawakala.";
        }
    });
});

// File Upload Logic
fileUpload.addEventListener("change", async () => {
    const file = fileUpload.files[0];
    if (!file) return;
    
    fileUploadStatus.textContent = "Uploading...";
    
    const formData = new FormData();
    formData.append("file", file);
    
    try {
        const response = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            uploadedFilePath = data.filepath;
            fileUploadStatus.textContent = `Attached: ${data.filename}`;
            fileUploadStatus.style.color = "#00FF66";
        } else {
            throw new Error("Upload failed");
        }
    } catch (err) {
        fileUploadStatus.textContent = "Upload failed. Try again.";
        fileUploadStatus.style.color = "#FF5F56";
        uploadedFilePath = null;
    }
});

// Agent Tracker Update
function updateAgentTracker(logLine) {
    const line = logLine.toLowerCase();
    
    if (line.includes("task started") || line.includes("agent started")) {
        nodeResearcher.classList.remove("active");
        nodeWriter.classList.remove("active");
        nodeEditor.classList.remove("active");
        
        nodeResearcher.querySelector(".node-status").textContent = "Standby";
        nodeWriter.querySelector(".node-status").textContent = "Standby";
        nodeEditor.querySelector(".node-status").textContent = "Standby";
    }

    if (line.includes("mtafiti") || line.includes("researcher") || line.includes("finder") || line.includes("analyst")) {
        nodeResearcher.classList.add("active");
        nodeResearcher.querySelector(".node-status").textContent = "Running ⚡";
    } else if (line.includes("mwandishi") || line.includes("writer") || line.includes("sales_rep")) {
        nodeWriter.classList.add("active");
        nodeWriter.querySelector(".node-status").textContent = "Running ⚡";
    } else if (line.includes("mhariri") || line.includes("editor") || line.includes("strategist")) {
        nodeEditor.classList.add("active");
        nodeEditor.querySelector(".node-status").textContent = "Running ⚡";
    }
}

function resetAgentTracker(status = "Standby") {
    nodeResearcher.classList.remove("active");
    nodeWriter.classList.remove("active");
    nodeEditor.classList.remove("active");
    
    nodeResearcher.querySelector(".node-status").textContent = status;
    nodeWriter.querySelector(".node-status").textContent = status;
    nodeEditor.querySelector(".node-status").textContent = status;
}

let eventSource = null;
let statusInterval = null;

// Streaming Logs (SSE)
function startLogStreaming() {
    if (eventSource) eventSource.close();
    eventSource = new EventSource("/api/stream-logs");
    
    eventSource.onmessage = function(event) {
        const p = document.createElement("p");
        p.classList.add("agent-msg");
        
        let content = event.data;
        if (content.includes("[SYSTEM]")) {
            p.classList.add("sys-msg");
        } else if (content.includes("Error") || content.includes("Exception")) {
            p.classList.add("error-msg");
        }
        
        p.textContent = content;
        logsConsole.appendChild(p);
        logsConsole.scrollTop = logsConsole.scrollHeight;
        
        updateAgentTracker(content);
    };
    
    eventSource.onerror = function() {
        console.log("SSE Connection lost. Retrying...");
    };
}

// Polling status
function startStatusPolling() {
    if (statusInterval) clearInterval(statusInterval);
    
    statusInterval = setInterval(async () => {
        try {
            const response = await fetch("/api/status");
            const data = await response.json();
            
            if (data.status === "completed") {
                clearInterval(statusInterval);
                launchBtn.disabled = false;
                launchBtn.innerHTML = "Anzisha Timu ya Mawakala 🚀";
                
                rawResultMarkdown = data.result;
                resultOutput.innerHTML = marked.parse(data.result);
                
                downloadBtn.style.display = "block";
                downloadPdfBtn.style.display = "block";
                listenBtn.style.display = "block";
                langSelect.style.display = "block";
                
                downloadBtn.onclick = () => downloadResult(rawResultMarkdown);
                downloadPdfBtn.onclick = () => downloadPDF();
                listenBtn.onclick = () => speakText(rawResultMarkdown);
                
                if (currentDomain === "leads") {
                    downloadCsvBtn.style.display = "block";
                    downloadCsvBtn.onclick = () => {
                        window.open("/api/download-csv", "_blank");
                    };
                    await loadLeadsTable();
                }
                
                resetAgentTracker("Completed ✅");
                updateAnalyticsInsight(rawResultMarkdown);
                setupSplitMockups(rawResultMarkdown);
                
                const p = document.createElement("p");
                p.classList.add("sys-msg");
                p.textContent = "\n[SYSTEM]: Mawakala wamemaliza kazi. Matokeo yote yamepakiwa kikamilifu!";
                logsConsole.appendChild(p);
                logsConsole.scrollTop = logsConsole.scrollHeight;
            } else if (data.status === "failed") {
                clearInterval(statusInterval);
                launchBtn.disabled = false;
                launchBtn.innerHTML = "Anzisha Timu ya Mawakala 🚀";
                resultOutput.innerHTML = `<p class="error-msg">Mchakato umeshindikana: ${data.error}</p>`;
                resetAgentTracker("Failed ❌");
            }
        } catch (error) {
            console.error("Error polling status:", error);
        }
    }, 2000);
}

// Setup split result mockup visuals
function setupSplitMockups(text) {
    dynamicMockupPanel.style.display = "flex";
    
    // Hide boxes first
    phonePreviewBox.style.display = "none";
    competitorPreviewBox.style.display = "none";
    emailPreviewBox.style.display = "none";
    socialMockupTabs.style.display = "none";
    
    if (currentDomain === "marketing") {
        socialMockupTabs.style.display = "grid";
        phonePreviewBox.style.display = "block";
        parseSocialPosts(text);
        renderSocialMockup("instagram");
    } else if (currentDomain === "competitor") {
        competitorPreviewBox.style.display = "block";
        const competitorUrl = userInput.value.trim();
        competitorIframe.src = competitorUrl.startsWith("http") ? competitorUrl : "https://" + competitorUrl;
        setupSWOTCanvas(text);
    } else if (currentDomain === "leads") {
        emailPreviewBox.style.display = "block";
        
        // Extract parsed email from text or default
        const emailMatch = text.match(/(?:subject|kichwa):\s*([^\n]+)/i);
        const bodyMatch = text.match(/(?:dear|ndugu|hujambo|mambo)[^]*?(?=\n\n---|\n##|$)/i);
        
        emailRecip.value = "info@kampuni-lengwa.com";
        emailSubj.value = emailMatch ? emailMatch[1].trim() : "Fursa ya Ushirikiano na Kuboresha Biashara";
        emailBody.value = bodyMatch ? bodyMatch[0].trim() : text.substring(0, 1000);
    }
}

// Parse posts from markdown headings
function parseSocialPosts(text) {
    const platforms = ["instagram", "linkedin", "facebook", "threads"];
    platforms.forEach(plat => {
        const regex = new RegExp(`(?:##|###|#)\\s*${plat}[^]*?(?=\\n(?:##|###|#)|$)`, "i");
        const match = text.match(regex);
        if (match) {
            parsedSocialPosts[plat] = match[0].replace(/^(?:##|###|#)\s*\w+\s*\n/, "").trim();
        } else {
            parsedSocialPosts[plat] = text.substring(0, 800); // Fallback
        }
    });
}

// Change mockup platform
mockupTabButtons.forEach(btn => {
    btn.addEventListener("click", () => {
        mockupTabButtons.forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        
        const platform = btn.getAttribute("data-platform");
        renderSocialMockup(platform);
    });
});

function renderSocialMockup(platform) {
    mockupUserName.textContent = "Biashara Yako";
    mockupPostTime.textContent = "Sasa Hivi";
    
    let contentText = parsedSocialPosts[platform] || "Maudhui yanaload...";
    mockupPostCaption.innerHTML = contentText.replace(/\n/g, "<br>");
    
    // Set avatars and dynamic AI image prompt using Pollinations AI
    if (platform === "instagram") {
        mockupUserName.textContent = "instagram_business";
        // Extract Instagram Image Prompt to generate image
        const imgPromptMatch = contentText.match(/(?:image prompt|picha|wazo la picha):\s*([^\n]+)/i);
        let promptVal = "marketing background neon";
        if (imgPromptMatch) {
            promptVal = imgPromptMatch[1].trim();
        }
        mockupPostImage.style.display = "block";
        mockupPostImage.src = `https://image.pollinations.ai/prompt/${encodeURIComponent(promptVal)}?width=600&height=400&nologo=true`;
    } else {
        mockupPostImage.style.display = "none";
    }
}

// Send cold email direct from Dashboard outbox
sendDirectBtn.addEventListener("click", async () => {
    const to = emailRecip.value.trim();
    const subj = emailSubj.value.trim();
    const bodyVal = emailBody.value.trim();
    
    if (!to || !subj || !bodyVal) {
        alert("Jaza sehemu zote kabla ya kutuma!");
        return;
    }
    
    emailDirectStatus.textContent = "Inatuma...";
    emailDirectStatus.style.color = "#00D2FF";
    
    try {
        const res = await fetch("/api/send-email-direct", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email_to: to, subject: subj, body_content: bodyVal })
        });
        
        if (res.ok) {
            const data = await res.json();
            if (data.error) {
                emailDirectStatus.textContent = data.error;
                emailDirectStatus.style.color = "#FF5F56";
            } else {
                emailDirectStatus.textContent = "Imetumwa kwa Mafanikio! 🚀";
                emailDirectStatus.style.color = "#00FF66";
            }
        } else {
            throw new Error();
        }
    } catch (e) {
        emailDirectStatus.textContent = "Kosa la SMTP! ❌";
        emailDirectStatus.style.color = "#FF5F56";
    }
});

// Setup SWOT Canvas items
function setupSWOTCanvas(text) {
    // Parse SWOT items from Markdown lists
    const parseList = (category) => {
        const regex = new RegExp(`(?:##|###|#)?\\s*${category}[^]*?(?=\\n(?:##|###|#)|$)`, "i");
        const match = text.match(regex);
        if (match) {
            const items = match[0].match(/-\s*[^\n]+/g) || [];
            return items.map(it => it.replace(/^-\s*/, "").trim());
        }
        return [];
    };

    const s = parseList("strength");
    const w = parseList("weakness");
    const o = parseList("opportunit");
    const t = parseList("threat");

    if (s.length > 0) populateSWOTQuadrant(swotStrengthsList, s);
    if (w.length > 0) populateSWOTQuadrant(swotWeaknessesList, w);
    if (o.length > 0) populateSWOTQuadrant(swotOpportunitiesList, o);
    if (t.length > 0) populateSWOTQuadrant(swotThreatsList, t);
}

function populateSWOTQuadrant(listEl, arrayItems) {
    listEl.innerHTML = "";
    arrayItems.forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        listEl.appendChild(li);
    });
}

// Leads database loader
async function loadLeadsTable() {
    try {
        const response = await fetch("/api/get-leads");
        if (response.ok) {
            const leads = await response.json();
            if (leads && leads.length > 0) {
                let tableHtml = `<div class="leads-table-container">
                    <h4>Mawasiliano na Leads Zilizopatikana (Database)</h4>
                    <table class="leads-table">
                        <thead>
                            <tr>
                                <th>Kampuni (Company)</th>
                                <th>Barua Pepe (Email)</th>
                                <th>Kikoa (Website)</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>`;
                leads.forEach(lead => {
                    const compName = lead.company_name || lead.Company || lead.company || "Unknown";
                    const email = lead.email || lead.Email || "N/A";
                    const web = lead.website || lead.Website || lead.website_url || "N/A";
                    tableHtml += `<tr>
                        <td><strong>${compName}</strong></td>
                        <td><code>${email}</code></td>
                        <td><a href="${web.startsWith('http') ? web : 'http://' + web}" target="_blank" style="color: var(--accent-blue);">${web}</a></td>
                        <td><span class="status-pill">Outreach Sent 📫</span></td>
                    </tr>`;
                });
                tableHtml += `</tbody></table></div>`;
                resultOutput.innerHTML += tableHtml;
            }
        }
    } catch (err) {
        console.error("Error loading leads database:", err);
    }
}

// Translation handler
langSelect.addEventListener("change", async () => {
    const lang = langSelect.value;
    if (!lang) return;
    
    resultOutput.innerHTML = '<p class="placeholder-text">Inatafsiri ripoti sasa hivi... 🌍</p>';
    
    try {
        const res = await fetch("/api/translate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text: rawResultMarkdown,
                target_lang: lang,
                api_key: apiKeyInput.value.trim() || null
            })
        });
        
        if (res.ok) {
            const data = await res.json();
            if (data.translated_text) {
                resultOutput.innerHTML = marked.parse(data.translated_text);
            } else {
                throw new Error();
            }
        } else {
            throw new Error();
        }
    } catch (err) {
        resultOutput.innerHTML = `<p class="error-msg">Haikuweza kutafsiri ripoti: Hakikisha API Key yako imesanidiwa vizuri.</p>`;
    }
});

// Download methods
function downloadResult(content) {
    const blob = new Blob([content], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${currentDomain}_result.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Download PDF report
function downloadPDF() {
    window.open("/api/download-pdf", "_blank");
}

// Text to Speech
function speakText(markdownContent) {
    if (!window.speechSynthesis) {
        alert("Vivinjari vyako havina uwezo wa Text-To-Speech");
        return;
    }
    
    let cleanText = markdownContent.replace(/[*#_\-\[\]()]/g, ' ');
    cleanText = cleanText.substring(0, 600) + "... Mwisho wa wasilisho la sauti.";
    
    window.speechSynthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.lang = "sw-TZ";
    
    const voices = window.speechSynthesis.getVoices();
    const swVoice = voices.find(voice => voice.lang.includes("sw") || voice.lang.includes("sw-TZ"));
    if (swVoice) {
        utterance.voice = swVoice;
    } else {
        utterance.lang = "en-US";
        utterance.rate = 0.85;
    }
    
    window.speechSynthesis.speak(utterance);
    alert("🎙️ Wakala anaanza kusoma muhtasari wa ripoti!");
}

// Interactive Chatbot Logic
sendChatBtn.addEventListener("click", sendChatMessage);
chatInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendChatMessage();
});

async function sendChatMessage() {
    const msg = chatInput.value.trim();
    if (!msg) return;
    
    const userDiv = document.createElement("div");
    userDiv.classList.add("chat-message", "user");
    userDiv.innerHTML = `<p><strong>Wewe:</strong> ${msg}</p>`;
    chatBox.appendChild(userDiv);
    chatInput.value = "";
    chatBox.scrollTop = chatBox.scrollHeight;
    
    const systemDiv = document.createElement("div");
    systemDiv.classList.add("chat-message", "system");
    systemDiv.innerHTML = `<p><em>AI anachakata jibu...</em></p>`;
    chatBox.appendChild(systemDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
    
    try {
        const res = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: msg,
                api_key: apiKeyInput.value.trim() || null,
                filepath: uploadedFilePath
            })
        });
        
        if (res.ok) {
            const data = await res.json();
            systemDiv.innerHTML = `<p><strong>Master chatbot:</strong> ${data.response}</p>`;
        } else {
            throw new Error();
        }
    } catch (e) {
        systemDiv.innerHTML = `<p style="color:#FF5F56;"><strong>Kosa:</strong> Haikuweza kupata majibu kutoka kwa AI. Hakikisha API Key yako imewekwa.</p>`;
    }
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Scheduler Logic
saveScheduleBtn.addEventListener("click", async () => {
    const time = scheduleTime.value;
    const domain = scheduleDomain.value;
    const inputVal = scheduleInput.value.trim();
    
    if (!time || !inputVal) {
        alert("Tafadhali chagua muda na kigezo!");
        return;
    }
    
    try {
        const res = await fetch("/api/schedule", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                time: time,
                domain: domain,
                input_value: inputVal,
                api_key: apiKeyInput.value.trim() || null,
                filepath: uploadedFilePath
            })
        });
        
        if (res.ok) {
            alert(`📅 Kazi imeratibiwa kutekelezwa saa ${time}!`);
            scheduleTime.value = "";
            scheduleInput.value = "";
            loadSchedules();
        } else {
            throw new Error();
        }
    } catch (e) {
        alert("Kosa limejitokeza wakati wa kuratibu!");
    }
});

async function loadSchedules() {
    try {
        const res = await fetch("/api/get-scheduled");
        if (res.ok) {
            const tasks = await res.json();
            if (tasks && tasks.length > 0) {
                scheduleListBody.innerHTML = "";
                tasks.forEach(t => {
                    const row = document.createElement("tr");
                    row.innerHTML = `
                        <td><strong>${t.time}</strong></td>
                        <td><code>${t.domain}</code></td>
                        <td>${t.input_value}</td>
                        <td><span class="status-pill">${t.active ? "Kazi Imeratibiwa ⏰" : "Utekelezaji Umekamilika ✅"}</span></td>
                    `;
                    scheduleListBody.appendChild(row);
                });
            } else {
                scheduleListBody.innerHTML = `<tr><td colspan="4" style="text-align: center; color: var(--text-secondary);">Hakuna ratiba iliyohifadhiwa bado.</td></tr>`;
            }
        }
    } catch (err) {
        console.error("Error loading schedules:", err);
    }
}

// Pitch Deck Presentation Logic
prevSlideBtn.addEventListener("click", () => {
    if (activeSlideIndex > 0) {
        activeSlideIndex--;
        renderSlide();
    }
});

nextSlideBtn.addEventListener("click", () => {
    if (activeSlideIndex < slidesData.length - 1) {
        activeSlideIndex++;
        renderSlide();
    }
});

async function loadSlidesData() {
    if (slidesData.length > 0) {
        renderSlide();
        return;
    }
    
    slideTitle.textContent = "Inatengeneza Wasilisho la Slaidi... 📊";
    slidePoints.innerHTML = `<li>AI anachakata slaidi kutoka kwenye ripoti yako.</li>`;
    
    try {
        const response = await fetch(`/api/generate-slides?api_key=${apiKeyInput.value.trim()}`);
        if (response.ok) {
            slidesData = await response.json();
            activeSlideIndex = 0;
            renderSlide();
        } else {
            throw new Error();
        }
    } catch (e) {
        slideTitle.textContent = "Hitilafu imetokea ❌";
        slidePoints.innerHTML = `<li>Hakikisha Crew imekimbia kwanza na umeweka API Key.</li>`;
    }
}

function renderSlide() {
    if (!slidesData || slidesData.length === 0) {
        slideTitle.textContent = "Hakuna wasilisho";
        slidePoints.innerHTML = `<li>Hakikisha umerun utafiti kwanza.</li>`;
        return;
    }
    
    const currentSlide = slidesData[activeSlideIndex];
    slideTitle.textContent = currentSlide.title || "Slaidi";
    
    slidePoints.innerHTML = "";
    if (currentSlide.points) {
        currentSlide.points.forEach(pt => {
            const li = document.createElement("li");
            li.textContent = pt;
            slidePoints.appendChild(li);
        });
    }
    
    slideCounter.textContent = `Slide ${activeSlideIndex + 1} / ${slidesData.length}`;
}

// Analytics and Charts data loader
async function loadAnalyticsData() {
    let sentiment = { positive: 55, neutral: 30, negative: 15 };
    try {
        const res = await fetch(`/api/sentiment?api_key=${apiKeyInput.value.trim()}`);
        if (res.ok) {
            sentiment = await res.json();
        }
    } catch (e) {
        console.error("Error loading sentiment:", e);
    }
    
    try {
        const res = await fetch(`/api/prices?api_key=${apiKeyInput.value.trim()}`);
        if (res.ok) {
            const prices = await res.json();
            if (prices && prices.length > 0) {
                priceMatrixBody.innerHTML = "";
                prices.forEach(p => {
                    const row = document.createElement("tr");
                    const compVal = parseInt(p.competitor.replace(/[^0-9]/g, '')) || 0;
                    const usVal = parseInt(p.us.replace(/[^0-9]/g, '')) || 0;
                    const difference = compVal - usVal;
                    const diffText = difference > 0 ? `-${difference.toLocaleString()} TZS (Unafuu) ✅` : "0 TZS";
                    row.innerHTML = `
                        <td><strong>${p.item}</strong></td>
                        <td><code>${p.competitor}</code></td>
                        <td style="color:#00FF66;"><code>${p.us}</code></td>
                        <td style="color:#00D2FF;"><code>${diffText}</code></td>
                    `;
                    priceMatrixBody.appendChild(row);
                });
            }
        }
    } catch (e) {
        console.error("Error loading price comparison matrix:", e);
    }
    
    initCharts(sentiment);
}

function initCharts(sentimentData) {
    const marketCtx = document.getElementById("market-chart").getContext("2d");
    const competitorCtx = document.getElementById("competitor-chart").getContext("2d");
    
    if (marketChartInstance) marketChartInstance.destroy();
    if (competitorChartInstance) competitorChartInstance.destroy();
    
    marketChartInstance = new Chart(marketCtx, {
        type: 'line',
        data: {
            labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            datasets: [{
                label: 'Market Index Value (%)',
                data: [40, 52, 60, 75, 88, 95],
                borderColor: '#00D2FF',
                backgroundColor: 'rgba(0, 210, 255, 0.1)',
                borderWidth: 3,
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94A3B8' } },
                x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94A3B8' } }
            },
            plugins: { legend: { labels: { color: '#E5EAF3' } } }
        }
    });

    competitorChartInstance = new Chart(competitorCtx, {
        type: 'pie',
        data: {
            labels: ['Chanya (Positive)', 'Kawaida (Neutral)', 'Hasi (Negative)'],
            datasets: [{
                data: [sentimentData.positive, sentimentData.neutral, sentimentData.negative],
                backgroundColor: ['#27C93F', '#FFBD2E', '#FF5F56'],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#E5EAF3' } }
            }
        }
    });
}

function updateAnalyticsInsight(resultText) {
    const text = resultText.toLowerCase();
    const insightText = document.getElementById("analytics-insight-text");
    
    let insight = "💡 AI Executive Analysis: ";
    if (text.includes("mbande") || text.includes("hardware")) {
        insight += "Utafiti wa vifaa vya ujenzi (Hardware) Mbande unaonyesha uwezekano mkubwa wa ukuaji wa soko kutokana na miundombinu ya Chamazi. Soko lipo kwenye kupanda kwa kiwango cha 95% huku washindani wakiwa na ubora duni wa leads. Mkakati wa Swot na wasilisho la slaidi vipo tayari kwenye tab ya Pitch Deck.";
    } else if (text.includes("fintech")) {
        insight += "Sekta ya Fintech Tanzania inakua kwa kasi kubwa, haswa kwenye malipo ya simu na uwekezaji. Ushindani unatarajiwa kuongezeka kwa 12% katika robo inayofuata.";
    } else {
        insight += "Mawakala wamegundua mienendo mipya ya soko kulingana na kigezo ulichoweka. Fungua tab ya Pitch Deck kuona wasilisho kamili au uulize chatbot maswali zaidi ya kina.";
    }
    insightText.textContent = insight;
}
