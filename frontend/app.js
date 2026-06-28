// App Controller for Aura Underwriting Support Platform
document.addEventListener("DOMContentLoaded", () => {
    // API base URL configuration (empty string means relative to current host)
    const API_BASE = "";

    // DOM Elements
    const tabs = document.querySelectorAll(".sidebar-nav li");
    const tabPanels = document.querySelectorAll(".tab-panel");
    const pageTitle = document.getElementById("page-title");
    const pageSubtitle = document.getElementById("page-subtitle");
    const quickEvaluateBtn = document.getElementById("quick-evaluate-btn");
    
    // Form and Results Panel Elements
    const underwritingForm = document.getElementById("underwriting-form");
    const btnSubmit = document.getElementById("btn-submit-application");
    const resultPanel = document.getElementById("result-panel");
    const resultPlaceholder = document.getElementById("result-placeholder");
    const resultLoading = document.getElementById("result-loading");
    const resultContent = document.getElementById("result-content");
    
    // Result Outputs
    const decisionBadge = document.getElementById("decision-badge");
    const decisionTitle = document.getElementById("decision-title");
    const riskScoreValue = document.getElementById("risk-score-value");
    const riskGaugeFill = document.getElementById("risk-gauge-fill");
    const riskLevelValue = document.getElementById("risk-level-value");
    const fraudScoreValue = document.getElementById("fraud-score-value");
    const fraudGaugeFill = document.getElementById("fraud-gauge-fill");
    const fraudStatusValue = document.getElementById("fraud-status-value");
    const claimProbabilityValue = document.getElementById("claim-probability-value");
    const claimProbabilityFill = document.getElementById("claim-probability-fill");
    const premiumRecommendedValue = document.getElementById("premium-recommended-value");
    
    // Table and Audit Logs
    const historyTableBody = document.getElementById("history-table-body");
    const refreshHistoryBtn = document.getElementById("refresh-history-btn");
    
    // Stats elements
    const statTotalApps = document.getElementById("stat-total-apps");
    const statAvgRisk = document.getElementById("stat-avg-risk");
    const statAvgPremium = document.getElementById("stat-avg-premium");
    const statRejectionRate = document.getElementById("stat-rejection-rate");
    
    // Health Elements
    const healthApiStatus = document.getElementById("health-api-status");
    const healthApiTimestamp = document.getElementById("health-api-timestamp");
    const healthModelsLoaded = document.getElementById("health-models-loaded");
    const copyMetricsUrlBtn = document.getElementById("copy-metrics-url-btn");

    // Toast element
    const toast = document.getElementById("toast-container");

    // Sub-tabs and Extraction DOM Elements
    const subTabs = document.querySelectorAll(".sub-tab");
    const subTabPanels = document.querySelectorAll(".sub-tab-panel");
    const pasteForm = document.getElementById("paste-form");
    const pasteTextarea = document.getElementById("paste-textarea");
    const btnSubmitPaste = document.getElementById("btn-submit-paste");
    
    const uploadFormPdf = document.getElementById("upload-pdf-form");
    const uploadZonePdf = document.getElementById("upload-pdf-zone");
    const uploadZoneContentPdf = document.getElementById("upload-pdf-zone-content");
    const fileInputPdf = document.getElementById("file-input-pdf");
    const fileInfoPdf = document.getElementById("file-info-pdf");
    const fileNamePdf = document.getElementById("file-name-pdf");
    const fileSizePdf = document.getElementById("file-size-pdf");
    const btnRemoveFilePdf = document.getElementById("btn-remove-file-pdf");
    const btnSelectFilePdf = document.getElementById("btn-select-file-pdf");
    const btnSubmitUploadPdf = document.getElementById("btn-submit-upload-pdf");

    const uploadFormTxt = document.getElementById("upload-txt-form");
    const uploadZoneTxt = document.getElementById("upload-txt-zone");
    const uploadZoneContentTxt = document.getElementById("upload-txt-zone-content");
    const fileInputTxt = document.getElementById("file-input-txt");
    const fileInfoTxt = document.getElementById("file-info-txt");
    const fileNameTxt = document.getElementById("file-name-txt");
    const fileSizeTxt = document.getElementById("file-size-txt");
    const btnRemoveFileTxt = document.getElementById("btn-remove-file-txt");
    const btnSelectFileTxt = document.getElementById("btn-select-file-txt");
    const btnSubmitUploadTxt = document.getElementById("btn-submit-upload-txt");
    
    const warningBanner = document.getElementById("validation-warning-banner");
    const warningList = document.getElementById("validation-warning-list");
    const reportTextBox = document.getElementById("report-text-box");
    const copyReportBtn = document.getElementById("copy-report-btn");
    const themeToggleBtn = document.getElementById("theme-toggle-btn");

    function updateChartColors() {
        if (typeof charts === 'undefined' || Object.keys(charts).length === 0) return;
        const isLight = document.body.classList.contains("light-theme");
        const textColor = isLight ? '#374151' : '#9ca3af'; // Darker text for visibility on light theme
        const gridColor = isLight ? 'rgba(0,0,0,0.1)' : 'rgba(255,255,255,0.05)';
        const cardBg = isLight ? 'rgba(255,255,255,1)' : 'rgba(19, 27, 46, 1)';

        Object.values(charts).forEach(chart => {
            if (chart.options.plugins && chart.options.plugins.legend && chart.options.plugins.legend.labels) {
                chart.options.plugins.legend.labels.color = textColor;
            }
            if (chart.options.scales) {
                if (chart.options.scales.x) {
                    if (!chart.options.scales.x.ticks) chart.options.scales.x.ticks = {};
                    chart.options.scales.x.ticks.color = textColor;
                    
                    if (!chart.options.scales.x.grid) chart.options.scales.x.grid = {};
                    chart.options.scales.x.grid.color = gridColor;
                    
                    if (chart.options.scales.x.title) chart.options.scales.x.title.color = textColor;
                }
                if (chart.options.scales.y) {
                    if (!chart.options.scales.y.ticks) chart.options.scales.y.ticks = {};
                    chart.options.scales.y.ticks.color = textColor;
                    
                    if (!chart.options.scales.y.grid) chart.options.scales.y.grid = {};
                    chart.options.scales.y.grid.color = gridColor;
                    
                    if (chart.options.scales.y.title) chart.options.scales.y.title.color = textColor;
                }
            }
            if (chart.config.type === 'doughnut' && chart.data.datasets.length > 0) {
                chart.data.datasets[0].borderColor = cardBg;
            }
            chart.update();
        });
    }

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener("click", () => {
            document.body.classList.toggle("light-theme");
            document.body.classList.toggle("dark-theme");
            const isLight = document.body.classList.contains("light-theme");
            themeToggleBtn.innerHTML = isLight ? '<i class="fa-solid fa-moon"></i>' : '<i class="fa-solid fa-sun"></i>';
            updateChartColors();
        });
    }

    // --- SUB-TAB ROUTING ---
    subTabs.forEach(subTab => {
        subTab.addEventListener("click", () => {
            const targetSubtab = subTab.getAttribute("data-subtab");
            
            subTabs.forEach(s => s.classList.remove("active"));
            subTab.classList.add("active");
            
            subTabPanels.forEach(panel => {
                if (panel.id === `subtab-panel-${targetSubtab}`) {
                    panel.style.display = "block";
                } else {
                    panel.style.display = "none";
                }
            });
        });
    });

    // --- RESULT PRESENTATION AND REPORT GENERATOR ---
    function displayResults(result, appId, warnings = []) {
        resultLoading.classList.add("d-none");
        resultContent.classList.remove("d-none");
        
        // Reset submit buttons
        btnSubmit.disabled = false;
        if (btnSubmitPaste) btnSubmitPaste.disabled = false;
        if (typeof btnSubmitUploadPdf !== 'undefined' && btnSubmitUploadPdf) btnSubmitUploadPdf.disabled = false;
        if (typeof btnSubmitUploadTxt !== 'undefined' && btnSubmitUploadTxt) btnSubmitUploadTxt.disabled = false;

        // Warnings Banner
        if (warnings && warnings.length > 0) {
            warningList.innerHTML = warnings.map(w => `<li>${w}</li>`).join("");
            warningBanner.classList.remove("d-none");
        } else {
            warningBanner.classList.add("d-none");
            warningList.innerHTML = "";
        }

        // Decision Badge & Title
        const formattedDecision = result.decision.replace("_", " ");
        decisionBadge.textContent = formattedDecision;
        decisionBadge.className = "decision-badge"; // reset classes
        
        if (result.decision === "APPROVE") {
            decisionBadge.classList.add("approve");
            decisionTitle.textContent = "APPLICATION APPROVED";
            decisionTitle.className = "text-green";
            resultPanel.style.borderColor = "rgba(16, 185, 129, 0.4)";
        } else if (result.decision === "MANUAL_REVIEW") {
            decisionBadge.classList.add("review");
            decisionTitle.textContent = "MANUAL REVIEW REQUIRED";
            decisionTitle.className = "text-orange";
            resultPanel.style.borderColor = "rgba(245, 158, 11, 0.4)";
        } else {
            decisionBadge.classList.add("reject");
            decisionTitle.textContent = "APPLICATION REJECTED";
            decisionTitle.className = "text-red";
            resultPanel.style.borderColor = "rgba(239, 68, 68, 0.4)";
        }

        // Risk Score
        riskScoreValue.textContent = result.risk_score;
        updateGauge(riskGaugeFill, result.risk_score);
        riskLevelValue.textContent = `${result.risk_level} Risk`;
        if (result.risk_level === "HIGH") riskLevelValue.className = "score-sub text-red";
        else if (result.risk_level === "MEDIUM") riskLevelValue.className = "score-sub text-orange";
        else riskLevelValue.className = "score-sub text-green";

        // Fraud Score
        fraudScoreValue.textContent = `${result.fraud_score}%`;
        updateGauge(fraudGaugeFill, result.fraud_score);
        
        let fraudStatus = "Safe";
        if (result.fraud_score > 70) fraudStatus = "High Risk";
        else if (result.fraud_score >= 30) fraudStatus = "Medium Risk";
        
        fraudStatusValue.textContent = fraudStatus;
        if (fraudStatus === "High Risk") fraudStatusValue.className = "score-sub text-red";
        else if (fraudStatus === "Medium Risk") fraudStatusValue.className = "score-sub text-orange";
        else fraudStatusValue.className = "score-sub text-green";

        // Claim Prob
        claimProbabilityValue.textContent = `${result.claim_probability}%`;
        claimProbabilityFill.style.width = `${result.claim_probability}%`;

        // Premium Recommendation
        premiumRecommendedValue.textContent = `$${result.recommended_premium.toLocaleString()}`;

        // Raw Text Report Box Generation
        const rawReport = `================================
UNDERWRITING ANALYSIS REPORT
================================
Application ID      : ${appId}
Risk Score          : ${result.risk_score}
Risk Level          : ${result.risk_level}
Claim Probability   : ${result.claim_probability}%
Fraud Score         : ${result.fraud_score}%
Recommended Premium : $${result.recommended_premium.toLocaleString()}
Decision            : ${formattedDecision}
================================`;
        reportTextBox.textContent = rawReport;
    }

    // --- COPY REPORT HANDLER ---
    if (copyReportBtn) {
        copyReportBtn.addEventListener("click", () => {
            navigator.clipboard.writeText(reportTextBox.textContent);
            showToast("Underwriting report copied to clipboard!");
        });
    }

    // Global Charts Instances
    let charts = {};

    // --- TAB ROUTING ---
    tabs.forEach(tab => {
        tab.addEventListener("click", (e) => {
            e.preventDefault();
            const targetTab = tab.getAttribute("data-tab");
            switchTab(targetTab);
        });
    });

    if (quickEvaluateBtn) {
        quickEvaluateBtn.addEventListener("click", () => {
            switchTab("application");
        });
    }

    function switchTab(tabId) {
        tabs.forEach(t => {
            if (t.getAttribute("data-tab") === tabId) {
                t.classList.add("active");
            } else {
                t.classList.remove("active");
            }
        });

        tabPanels.forEach(panel => {
            if (panel.id === `tab-${tabId}`) {
                panel.classList.add("active");
            } else {
                panel.classList.remove("active");
            }
        });

        // Update Headers
        const headerConfig = {
            dashboard: { title: "Operational Dashboard", subtitle: "High-level telemetry of automated policy reviews" },
            application: { title: "Underwriting Workspace", subtitle: "Evaluate applicant profiles and calculate recommended coverage" },
            history: { title: "Underwriting Database", subtitle: "Audit historical policies and model outcomes" },
            monitoring: { title: "System Dashboard", subtitle: "Real-time telemetry, model endpoints, and Prometheus metrics" }
        };

        if (headerConfig[tabId]) {
            pageTitle.textContent = headerConfig[tabId].title;
            pageSubtitle.textContent = headerConfig[tabId].subtitle;
        }

        // Trigger fetches if switching to history or dashboard
        if (tabId === "history") {
            loadHistory();
        } else if (tabId === "dashboard") {
            refreshDashboardData();
        }
    }

    // --- TOAST NOTIFICATIONS ---
    function showToast(message, type = "success") {
        toast.textContent = message;
        toast.className = "toast show";
        if (type === "error") {
            toast.style.borderLeft = "4px solid var(--color-reject)";
        } else {
            toast.style.borderLeft = "4px solid var(--color-approve)";
        }
        setTimeout(() => {
            toast.classList.remove("show");
        }, 4000);
    }

    // --- GAUGE ANIMATIONS ---
    function updateGauge(fillElement, score) {
        // Circumference = 2 * PI * r (for r=40, circumference is ~251.2)
        const circumference = 251.2;
        const offset = circumference - (score / 100) * circumference;
        fillElement.style.strokeDashoffset = offset;
    }

    // --- HEALTH CHECK POLL ---
    async function checkSystemHealth() {
        try {
            const res = await fetch(`${API_BASE}/health`);
            const data = await res.json();
            
            if (data.status === "healthy") {
                healthApiStatus.textContent = "Operational";
                healthApiStatus.className = "text-green";
                healthApiTimestamp.textContent = data.timestamp;
                
                if (data.models_cached) {
                    healthModelsLoaded.textContent = "Online (4/4 Loaded)";
                    healthModelsLoaded.className = "text-green";
                } else {
                    healthModelsLoaded.textContent = "Cache Warning";
                    healthModelsLoaded.className = "text-orange";
                }
            }
        } catch (e) {
            healthApiStatus.textContent = "Offline / Connection Failed";
            healthApiStatus.className = "text-red";
            healthModelsLoaded.textContent = "Offline";
            healthModelsLoaded.className = "text-red";
        }
    }

    copyMetricsUrlBtn.addEventListener("click", () => {
        const metricsUrl = `${window.location.origin}/metrics`;
        window.open(metricsUrl, "_blank");
        showToast("Opened raw Prometheus metrics in new tab");
    });

    // --- APPLICATION FORM SUBMISSION ---
    underwritingForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const age = parseInt(document.getElementById("applicant_age").value);
        const experience = parseInt(document.getElementById("driving_experience").value);

        // Consistency Check: driving experience cannot exceed age - 15
        if (experience > age - 15) {
            showToast("Error: Driving experience cannot exceed age minus 15.", "error");
            return;
        }

        // Show loading state
        resultPanel.classList.remove("empty");
        resultPlaceholder.classList.add("d-none");
        resultLoading.classList.remove("d-none");
        resultContent.classList.add("d-none");
        btnSubmit.disabled = true;

        const formData = new FormData(underwritingForm);
        const payload = {
            applicant_age: parseInt(formData.get("applicant_age")),
            gender: formData.get("gender"),
            state: formData.get("state"),
            vehicle_type: formData.get("vehicle_type"),
            vehicle_age: parseInt(formData.get("vehicle_age")),
            annual_mileage: parseInt(formData.get("annual_mileage")),
            driving_experience: parseInt(formData.get("driving_experience")),
            previous_claims: parseInt(formData.get("previous_claims")),
            claim_amount_history: parseFloat(formData.get("claim_amount_history")),
            policy_type: formData.get("policy_type"),
            credit_score: parseInt(formData.get("credit_score")),
            accidents_last_5_years: intOrZero(formData.get("accidents_last_5_years")),
            violations_last_5_years: intOrZero(formData.get("violations_last_5_years"))
        };

        try {
            const response = await fetch(`${API_BASE}/predict`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || "Server inference exception");
            }

            const result = await response.json();
            
            setTimeout(() => {
                displayResults(result, "UW-MANUAL", []);
                showToast("Underwriting evaluation complete.");
            }, 700);

        } catch (e) {
            resultLoading.classList.add("d-none");
            resultPlaceholder.classList.remove("d-none");
            btnSubmit.disabled = false;
            showToast(`Analysis failed: ${e.message}`, "error");
        }
    });

    function autoFillForm(data) {
        if (data.applicant_age) document.getElementById("applicant_age").value = data.applicant_age;
        if (data.gender) document.getElementById("gender").value = data.gender;
        if (data.credit_score) document.getElementById("credit_score").value = data.credit_score;
        if (data.driving_experience) document.getElementById("driving_experience").value = data.driving_experience;
        if (data.accidents_last_5_years !== undefined) document.getElementById("accidents_last_5_years").value = data.accidents_last_5_years;
        if (data.violations_last_5_years !== undefined) document.getElementById("violations_last_5_years").value = data.violations_last_5_years;
        if (data.vehicle_type) document.getElementById("vehicle_type").value = data.vehicle_type;
        if (data.vehicle_age) document.getElementById("vehicle_age").value = data.vehicle_age;
        if (data.annual_mileage) document.getElementById("annual_mileage").value = data.annual_mileage;
        if (data.policy_type) document.getElementById("policy_type").value = data.policy_type;
        if (data.state) document.getElementById("state").value = data.state;
        if (data.previous_claims !== undefined) document.getElementById("previous_claims").value = data.previous_claims;
        if (data.claim_amount_history !== undefined) document.getElementById("claim_amount_history").value = data.claim_amount_history;
        
        // Show the manual tab to let the user see the auto-populated form
        const manualTab = Array.from(subTabs).find(t => t.getAttribute('data-subtab') === 'manual');
        if (manualTab) manualTab.click();
        
        // Trigger prediction by submitting the form
        if (underwritingForm.checkValidity()) {
            underwritingForm.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
        } else {
            // Restore normal UI so user can fix it
            const resultPanel = document.getElementById("result-panel");
            const resultPlaceholder = document.getElementById("result-placeholder");
            const resultLoading = document.getElementById("result-loading");
            resultLoading.classList.add("d-none");
            resultPlaceholder.classList.remove("d-none");
            
            // Enable all submit buttons
            if (typeof btnSubmitPaste !== 'undefined' && btnSubmitPaste) btnSubmitPaste.disabled = false;
            if (typeof btnSubmitUploadPdf !== 'undefined' && btnSubmitUploadPdf) btnSubmitUploadPdf.disabled = false;
            if (typeof btnSubmitUploadTxt !== 'undefined' && btnSubmitUploadTxt) btnSubmitUploadTxt.disabled = false;
            
            showToast("Missing required fields. Please fill them manually.", "error");
            underwritingForm.reportValidity();
        }
    }

    // --- PASTE APPLICATION FORM SUBMISSION ---
    if (pasteForm) {
        pasteForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const textValue = pasteTextarea.value.trim();
            if (!textValue) return;

            resultPanel.classList.remove("empty");
            resultPlaceholder.classList.add("d-none");
            resultLoading.classList.remove("d-none");
            resultContent.classList.add("d-none");
            btnSubmitPaste.disabled = true;

            try {
                const extractRes = await fetch(`${API_BASE}/auto-fill`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ text: textValue })
                });

                if (!extractRes.ok) throw new Error("Failed to extract text data.");
                
                const extractData = await extractRes.json();
                autoFillForm(extractData.extracted_data);
                if (extractData.warnings && extractData.warnings.length > 0) {
                    showToast("Application parsed with warnings.", "error");
                }
            } catch (e) {
                resultLoading.classList.add("d-none");
                resultPlaceholder.classList.remove("d-none");
                btnSubmitPaste.disabled = false;
                showToast(`Extraction failed: ${e.message}`, "error");
            }
        });
    }

    // --- PDF UPLOAD INTERACTION & SUBMISSION ---
    let selectedFilePdf = null;
    if (btnSelectFilePdf) btnSelectFilePdf.addEventListener("click", () => fileInputPdf.click());
    if (fileInputPdf) fileInputPdf.addEventListener("change", (e) => { if (e.target.files.length > 0) handleFileSelectionPdf(e.target.files[0]); });
    
    if (uploadZonePdf) {
        ["dragenter", "dragover"].forEach(ev => uploadZonePdf.addEventListener(ev, e => { e.preventDefault(); uploadZonePdf.classList.add("dragover"); }));
        ["dragleave", "drop"].forEach(ev => uploadZonePdf.addEventListener(ev, e => { e.preventDefault(); uploadZonePdf.classList.remove("dragover"); }));
        uploadZonePdf.addEventListener("drop", e => { if (e.dataTransfer.files.length > 0) handleFileSelectionPdf(e.dataTransfer.files[0]); });
    }

    function handleFileSelectionPdf(file) {
        if (!file.name.toLowerCase().endsWith(".pdf")) return showToast("Only PDF supported.", "error");
        selectedFilePdf = file;
        fileNamePdf.textContent = file.name;
        fileSizePdf.textContent = `${(file.size / 1024).toFixed(0)} KB`;
        uploadZoneContentPdf.classList.add("d-none");
        fileInfoPdf.classList.remove("d-none");
        btnSubmitUploadPdf.disabled = false;
    }
    
    if (btnRemoveFilePdf) btnRemoveFilePdf.addEventListener("click", (e) => {
        e.stopPropagation(); selectedFilePdf = null; fileInputPdf.value = "";
        uploadZoneContentPdf.classList.remove("d-none"); fileInfoPdf.classList.add("d-none"); btnSubmitUploadPdf.disabled = true;
    });

    if (uploadFormPdf) {
        uploadFormPdf.addEventListener("submit", async (e) => {
            e.preventDefault();
            if (!selectedFilePdf) return;

            resultPanel.classList.remove("empty");
            resultPlaceholder.classList.add("d-none");
            resultLoading.classList.remove("d-none");
            resultContent.classList.add("d-none");
            btnSubmitUploadPdf.disabled = true;

            const formData = new FormData();
            formData.append("file", selectedFilePdf);

            try {
                const uploadRes = await fetch(`${API_BASE}/upload-pdf`, { method: "POST", body: formData });
                if (!uploadRes.ok) throw new Error("Failed to parse PDF.");
                
                const extractData = await uploadRes.json();
                autoFillForm(extractData.extracted_data);
                if (extractData.warnings && extractData.warnings.length > 0) {
                    showToast("PDF parsed with warnings.", "error");
                }
            } catch (e) {
                resultLoading.classList.add("d-none"); resultPlaceholder.classList.remove("d-none");
                btnSubmitUploadPdf.disabled = false; showToast(`Extraction failed: ${e.message}`, "error");
            }
        });
    }

    // --- TXT UPLOAD INTERACTION & SUBMISSION ---
    let selectedFileTxt = null;
    if (btnSelectFileTxt) btnSelectFileTxt.addEventListener("click", () => fileInputTxt.click());
    if (fileInputTxt) fileInputTxt.addEventListener("change", (e) => { if (e.target.files.length > 0) handleFileSelectionTxt(e.target.files[0]); });
    
    if (uploadZoneTxt) {
        ["dragenter", "dragover"].forEach(ev => uploadZoneTxt.addEventListener(ev, e => { e.preventDefault(); uploadZoneTxt.classList.add("dragover"); }));
        ["dragleave", "drop"].forEach(ev => uploadZoneTxt.addEventListener(ev, e => { e.preventDefault(); uploadZoneTxt.classList.remove("dragover"); }));
        uploadZoneTxt.addEventListener("drop", e => { if (e.dataTransfer.files.length > 0) handleFileSelectionTxt(e.dataTransfer.files[0]); });
    }

    function handleFileSelectionTxt(file) {
        if (!file.name.toLowerCase().endsWith(".txt")) return showToast("Only TXT supported.", "error");
        selectedFileTxt = file;
        fileNameTxt.textContent = file.name;
        fileSizeTxt.textContent = `${(file.size / 1024).toFixed(0)} KB`;
        uploadZoneContentTxt.classList.add("d-none");
        fileInfoTxt.classList.remove("d-none");
        btnSubmitUploadTxt.disabled = false;
    }
    
    if (btnRemoveFileTxt) btnRemoveFileTxt.addEventListener("click", (e) => {
        e.stopPropagation(); selectedFileTxt = null; fileInputTxt.value = "";
        uploadZoneContentTxt.classList.remove("d-none"); fileInfoTxt.classList.add("d-none"); btnSubmitUploadTxt.disabled = true;
    });

    if (uploadFormTxt) {
        uploadFormTxt.addEventListener("submit", async (e) => {
            e.preventDefault();
            if (!selectedFileTxt) return;

            resultPanel.classList.remove("empty");
            resultPlaceholder.classList.add("d-none");
            resultLoading.classList.remove("d-none");
            resultContent.classList.add("d-none");
            btnSubmitUploadTxt.disabled = true;

            const formData = new FormData();
            formData.append("file", selectedFileTxt);

            try {
                const uploadRes = await fetch(`${API_BASE}/upload-txt`, { method: "POST", body: formData });
                if (!uploadRes.ok) throw new Error("Failed to parse TXT.");
                
                const extractData = await uploadRes.json();
                autoFillForm(extractData.extracted_data);
                if (extractData.warnings && extractData.warnings.length > 0) {
                    showToast("TXT parsed with warnings.", "error");
                }
            } catch (e) {
                resultLoading.classList.add("d-none"); resultPlaceholder.classList.remove("d-none");
                btnSubmitUploadTxt.disabled = false; showToast(`Extraction failed: ${e.message}`, "error");
            }
        });
    }

    function intOrZero(val) {
        const parsed = parseInt(val);
        return isNaN(parsed) ? 0 : parsed;
    }

    // --- DATA LOG FETCHING & POPULATION ---
    async function loadHistory() {
        try {
            const res = await fetch(`${API_BASE}/applications`);
            const data = await res.json();
            populateHistoryTable(data);
            updateStatsBar(data);
        } catch (e) {
            console.error("Failed to load historical data logs", e);
        }
    }

    if (refreshHistoryBtn) {
        refreshHistoryBtn.addEventListener("click", () => {
            loadHistory();
            showToast("Underwriting log synced.");
        });
    }

    function populateHistoryTable(records) {
        if (!records || records.length === 0) {
            historyTableBody.innerHTML = `<tr><td colspan="8" class="text-center text-muted">No records found. Run a new application to log items.</td></tr>`;
            return;
        }

        historyTableBody.innerHTML = records.map(record => {
            const inputs = record.inputs;
            const preds = record.predictions;
            
            let badgeClass = "badge-amber";
            if (preds.decision === "APPROVE") badgeClass = "badge-green";
            if (preds.decision === "REJECT") badgeClass = "badge-red";
            
            const stateText = inputs.state ? `, ${inputs.state}` : "";
            
            return `
                <tr>
                    <td class="text-muted font-xs">${record.timestamp}</td>
                    <td>
                        <strong class="font-sm">Age: ${inputs.applicant_age} (${inputs.gender})</strong><br>
                        <span class="text-muted font-xs">Credit: ${inputs.credit_score} | Exp: ${inputs.driving_experience}y${stateText}</span>
                    </td>
                    <td>
                        <strong class="font-sm">${inputs.vehicle_type} (${inputs.policy_type})</strong><br>
                        <span class="text-muted font-xs">Age: ${inputs.vehicle_age}y | ${inputs.annual_mileage.toLocaleString()} mi</span>
                    </td>
                    <td>
                        <strong class="font-sm">${preds.risk_score}</strong>
                        <span class="text-muted font-xs">(${preds.risk_level})</span>
                    </td>
                    <td>
                        <strong class="font-sm">${preds.fraud_score}%</strong>
                    </td>
                    <td>
                        <strong class="font-sm">${preds.claim_probability}%</strong>
                    </td>
                    <td>
                        <strong class="text-accent">$${preds.recommended_premium.toLocaleString()}</strong>
                    </td>
                    <td>
                        <span class="badge ${badgeClass}">${preds.decision.replace("_", " ")}</span>
                    </td>
                </tr>
            `;
        }).join("");
    }

    function updateStatsBar(records) {
        if (!records || records.length === 0) {
            statTotalApps.textContent = "0";
            statAvgRisk.textContent = "0";
            statAvgPremium.textContent = "$0";
            statRejectionRate.textContent = "0%";
            return;
        }

        const total = records.length;
        const sumRisk = records.reduce((acc, r) => acc + r.predictions.risk_score, 0);
        const sumPremium = records.reduce((acc, r) => acc + r.predictions.recommended_premium, 0);
        const totalRejections = records.filter(r => r.predictions.decision === "REJECT").length;

        statTotalApps.textContent = total;
        statAvgRisk.textContent = Math.round(sumRisk / total);
        statAvgPremium.textContent = `$${Math.round(sumPremium / total).toLocaleString()}`;
        statRejectionRate.textContent = `${Math.round((totalRejections / total) * 100)}%`;
    }

    // --- CHART.JS CONFIGURATIONS ---
    function initCharts() {
        const colors = {
            primary: "#6366f1",
            accent: "#38bdf8",
            approve: "#10b981",
            review: "#f59e0b",
            reject: "#ef4444",
            grid: "rgba(255, 255, 255, 0.05)",
            text: "#9ca3af"
        };

        const standardOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: colors.text, font: { family: "Inter", size: 11 } }
                }
            },
            scales: {
                x: {
                    grid: { color: colors.grid },
                    ticks: { color: colors.text, font: { family: "Inter", size: 10 } }
                },
                y: {
                    grid: { color: colors.grid },
                    ticks: { color: colors.text, font: { family: "Inter", size: 10 } }
                }
            }
        };

        // Chart 1: Decisions Distribution (Bar Chart)
        const ctxDecision = document.getElementById("decision-distribution-chart").getContext("2d");
        charts.decision = new Chart(ctxDecision, {
            type: "bar",
            data: {
                labels: ["Approve", "Manual Review", "Reject"],
                datasets: [{
                    label: "Decisions Evaluated",
                    data: [0, 0, 0],
                    backgroundColor: [colors.approve + "4D", colors.review + "4D", colors.reject + "4D"],
                    borderColor: [colors.approve, colors.review, colors.reject],
                    borderWidth: 1.5,
                    borderRadius: 4
                }]
            },
            options: standardOptions
        });

        // Chart 2: Risk Categories (Doughnut)
        const ctxRisk = document.getElementById("risk-category-chart").getContext("2d");
        charts.risk = new Chart(ctxRisk, {
            type: "doughnut",
            data: {
                labels: ["Low Risk", "Medium Risk", "High Risk"],
                datasets: [{
                    data: [0, 0, 0],
                    backgroundColor: [colors.approve + "99", colors.review + "99", colors.reject + "99"],
                    borderColor: "rgba(19, 27, 46, 1)",
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: "right",
                        labels: { color: colors.text, font: { family: "Inter", size: 11 } }
                    }
                }
            }
        });

        // Chart 3: Premium Tier Type (Horizontal Bar)
        const ctxPremium = document.getElementById("premium-vehicle-chart").getContext("2d");
        charts.premium = new Chart(ctxPremium, {
            type: "bar",
            data: {
                labels: ["Basic", "Standard", "Premium"],
                datasets: [{
                    label: "Average Premium ($)",
                    data: [0, 0, 0],
                    backgroundColor: colors.accent + "4D",
                    borderColor: colors.accent,
                    borderWidth: 1.5,
                    borderRadius: 4
                }]
            },
            options: {
                ...standardOptions,
                indexAxis: 'y'
            }
        });

        // Chart 4: Risk Scatter Plot (Credit Score vs Claims History Amount)
        const ctxScatter = document.getElementById("risk-scatter-chart").getContext("2d");
        charts.scatter = new Chart(ctxScatter, {
            type: "scatter",
            data: {
                datasets: [{
                    label: "Credit Rating vs Claims",
                    data: [],
                    backgroundColor: colors.primary + "99"
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: { color: colors.text }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `Credit: ${context.parsed.x}, Claim: $${context.parsed.y}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: { display: true, text: "Credit Score", color: colors.text },
                        grid: { color: colors.grid },
                        ticks: { color: colors.text }
                    },
                    y: {
                        title: { display: true, text: "Claim History ($)", color: colors.text },
                        grid: { color: colors.grid },
                        ticks: { color: colors.text }
                    }
                }
            }
        });
    }

    async function refreshDashboardData() {
        try {
            const res = await fetch(`${API_BASE}/applications`);
            const data = await res.json();
            
            if (!charts.decision) return;

            updateStatsBar(data);

            // Populate Chart Data
            const decisions = { APPROVE: 0, MANUAL_REVIEW: 0, REJECT: 0 };
            const risks = { LOW: 0, MEDIUM: 0, HIGH: 0 };
            const premiumType = { Basic: { sum: 0, count: 0 }, Standard: { sum: 0, count: 0 }, Premium: { sum: 0, count: 0 } };
            const scatterPoints = [];

            data.forEach(item => {
                const preds = item.predictions;
                const inputs = item.inputs;

                // Decision count
                if (decisions[preds.decision] !== undefined) {
                    decisions[preds.decision]++;
                }

                // Risk category count
                if (risks[preds.risk_level] !== undefined) {
                    risks[preds.risk_level]++;
                }

                // Premium by policy type
                if (premiumType[inputs.policy_type] !== undefined) {
                    premiumType[inputs.policy_type].sum += preds.recommended_premium;
                    premiumType[inputs.policy_type].count++;
                }

                // Scatter point: credit score vs claim history amount
                scatterPoints.push({
                    x: inputs.credit_score,
                    y: inputs.claim_amount_history
                });
            });

            // Update Decision Chart
            charts.decision.data.datasets[0].data = [decisions.APPROVE, decisions.MANUAL_REVIEW, decisions.REJECT];
            charts.decision.update();

            // Update Risk Category Chart
            charts.risk.data.datasets[0].data = [risks.LOW, risks.MEDIUM, risks.HIGH];
            charts.risk.update();

            // Update Premium by Policy Type Chart
            const avgPremiums = ["Basic", "Standard", "Premium"].map(type => {
                const info = premiumType[type];
                return info.count > 0 ? Math.round(info.sum / info.count) : 0;
            });
            charts.premium.data.datasets[0].data = avgPremiums;
            charts.premium.update();

            // Update Scatter Plot (cap at 150 points for charts performance)
            charts.scatter.data.datasets[0].data = scatterPoints.slice(0, 150);
            charts.scatter.update();

        } catch (e) {
            console.error("Error refreshing dashboard charts:", e);
        }
    }

    // --- INITIALIZATION ---
    initCharts();
    loadHistory();
    checkSystemHealth();
    
    // Periodically poll API health (every 30 seconds)
    setInterval(checkSystemHealth, 30000);
});
