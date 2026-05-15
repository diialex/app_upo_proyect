// --- 0. CONTROL DEL MODO OSCURO (Persistente) ---
const themeToggle = document.getElementById('themeToggle');
const htmlTag = document.documentElement;

const savedTheme = localStorage.getItem('theme') || 'dark';
htmlTag.setAttribute('data-bs-theme', savedTheme);

if (themeToggle) {
    themeToggle.innerHTML = savedTheme === 'dark' 
        ? '<i class="bi bi-sun-fill text-warning"></i> Modo' 
        : '<i class="bi bi-moon-stars-fill text-secondary"></i> Modo';

    themeToggle.addEventListener('click', function() {
        const currentTheme = htmlTag.getAttribute('data-bs-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        
        htmlTag.setAttribute('data-bs-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        
        this.innerHTML = newTheme === 'dark' 
            ? '<i class="bi bi-sun-fill text-warning"></i> Modo' 
            : '<i class="bi bi-moon-stars-fill text-secondary"></i> Modo';
            
        if (typeof lastAffinitiesData !== 'undefined' && lastAffinitiesData && googleChartsReady) { 
            drawResults(lastAffinitiesData); 
        }
    });
}

// --- VARIABLES GLOBALES Y CONFIGURACIÓN ---
const API_KEY = "987651234ALUITRYHGTYUJFREGTYU";
let currentModelId = ""; 
let lastAffinitiesData = null; 

let googleChartsReady = false;
google.charts.load('current', {'packages':['corechart']});
google.charts.setOnLoadCallback(() => { googleChartsReady = true; });

const BRAND_COLORS = ['#4f46e5', '#0ea5e9', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6', '#f43f5e', '#84cc16', '#6366f1'];

// --- ARREGLO DEL BUG DE LAS PESTAÑAS ---
let currentDataAzul = null, currentOptionsAzul = null;
let currentDataRoja = null, currentOptionsRoja = null;
let chartRelGlobal = null, chartPctGlobal = null;

document.addEventListener('DOMContentLoaded', () => {
    const tabRel = document.getElementById('graph-rel-tab');
    if (tabRel) {
        tabRel.addEventListener('shown.bs.tab', () => {
            if(chartRelGlobal && currentDataAzul) chartRelGlobal.draw(currentDataAzul, currentOptionsAzul);
        });
    }

    const tabPct = document.getElementById('graph-pct-tab');
    if (tabPct) {
        tabPct.addEventListener('shown.bs.tab', () => {
            if(chartPctGlobal && currentDataRoja) chartPctGlobal.draw(currentDataRoja, currentOptionsRoja);
        });
    }
});


// --- 1. ENTRENAR MODELO ---
const trainForm = document.getElementById('trainForm');
if (trainForm) {
    trainForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        document.getElementById('btnTrain').disabled = true; 
        document.getElementById('trainLoading').classList.remove('d-none');
        const successDiv = document.getElementById('trainSuccess');
        if(successDiv) successDiv.classList.add('d-none');
        
        const formData = new FormData();
        formData.append("file", document.getElementById('excelFile').files[0]);
        formData.append("model_name", document.getElementById('modelName').value);
        formData.append("model_description", document.getElementById('modelDesc').value);
        formData.append("lang", document.getElementById('modelLang').value);
        formData.append("col_concepto", document.getElementById('colConcepto').value);
        formData.append("col_texto", document.getElementById('colTexto').value);

        try {
            const res = await fetch('/train', { method: 'POST', headers: { 'x-api-key': API_KEY }, body: formData });
            const data = await res.json();
            
            if (res.ok) {
                currentModelId = data.model_id;
                document.getElementById('displayModelId').innerText = currentModelId;
                document.getElementById('useModelId').value = currentModelId; 
                if(successDiv) successDiv.classList.remove('d-none');
                trainForm.reset();
            } else {
                const errorMsg = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
                alert("Error en validación: " + (errorMsg || data.message));
            }
        } catch (err) { 
            console.error("Error crítico capturado:", err);
            alert("Error en la interfaz: " + err.message); 
        } finally { 
            document.getElementById('btnTrain').disabled = false; 
            document.getElementById('trainLoading').classList.add('d-none'); 
        }
    });
}

// --- 2. EXPORTAR MODELO ---
async function exportModel() {
    try {
        const res = await fetch(`/export_model?model_id=${currentModelId}`, { headers: { 'x-api-key': API_KEY } });
        const blob = await res.blob(); const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a'); a.style.display = 'none'; a.href = url; a.download = `Modelo_${currentModelId.substring(0,8)}.json`;
        document.body.appendChild(a); a.click(); window.URL.revokeObjectURL(url);
    } catch (err) { alert("Error al exportar."); }
}

// --- 3. IMPORTAR MODELO JSON ---
async function importJsonModel() {
    const fileInput = document.getElementById('importJsonFile');
    if (fileInput.files.length === 0) return alert("Selecciona un archivo .json primero.");
    
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
        const res = await fetch('/import_model', { method: 'POST', headers: { 'x-api-key': API_KEY }, body: formData });
        const data = await res.json();
        if (res.ok) {
            document.getElementById('useModelId').value = data.model_id;
            currentModelId = data.model_id;
            alert(`Modelo restaurado: ${data.name}`);
        } else alert("Error importando: " + data.detail);
    } catch (err) { alert("Error de red al importar."); }
}

// --- 4. EXPORTAR RESULTADOS JSON ---
function exportResults() {
    if(!lastAffinitiesData) return;
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(lastAffinitiesData, null, 4));
    const a = document.createElement('a'); a.href = dataStr; a.download = "resultados_afinidad.json";
    document.body.appendChild(a); a.click(); a.remove();
}

// --- 4.5 IMPORTAR RESULTADOS JSON PREVIOS ---
function importAffinitiesJson() {
    const fileInput = document.getElementById('importResultsFile');
    if (!fileInput || fileInput.files.length === 0) return;
    
    const file = fileInput.files[0];
    const reader = new FileReader();
    
    reader.onload = function(e) {
        try {
            const parsedData = JSON.parse(e.target.result);
            if (Array.isArray(parsedData) && parsedData.length > 0 && parsedData[0].id_target) {
                drawResults(parsedData);
            } else {
                alert("El archivo no parece ser un reporte de resultados válido.");
            }
        } catch (err) {
            alert("Error leyendo el archivo JSON. Asegúrate de que no esté corrupto.");
        } finally {
            fileInput.value = ""; 
        }
    };
    reader.readAsText(file);
}

// --- 5. AUDITAR DOCUMENTO ---
const uploadForm = document.getElementById('uploadForm');
if (uploadForm) {
    uploadForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        document.getElementById('btnUpload').disabled = true; 
        const box = document.getElementById('loadingBox');
        if(box) box.classList.remove('d-none');
        
        const rPlaceholder = document.getElementById('resultsPlaceholder');
        if(rPlaceholder) rPlaceholder.classList.add('d-none'); 
        
        const dResults = document.getElementById('dynamicResults');
        if(dResults) dResults.classList.add('d-none');
        
        // Ponemos los botones en gris mientras procesa
        const bExport = document.getElementById('btnExportResults');
        if(bExport) {
            bExport.disabled = true;
            bExport.classList.add('btn-secondary');
            bExport.classList.remove('btn-success');
        }
        const bReport = document.getElementById('btnFullReport');
        if(bReport) {
            bReport.disabled = true;
            bReport.classList.add('btn-secondary');
            bReport.classList.remove('btn-primary');
        }

        const formData = new FormData();
        formData.append("file", document.getElementById('pdfFile').files[0]);
        formData.append("ip", "127.0.0.1"); 
        formData.append("model_id", document.getElementById('useModelId').value); 

        try {
            const res = await fetch('/upload_pdf', { method: 'POST', headers: { 'x-api-key': API_KEY }, body: formData });
            const data = await res.json();
            if (res.ok) checkStatus(data.request_id); else { alert("Error: " + data.detail); resetUI(); }
        } catch (err) { resetUI(); }
    });
}

async function checkStatus(reqId) {
    try {
        const res = await fetch(`/get_document_affinities?id_request=${reqId}&ip=127.0.0.1`, { headers: { 'x-api-key': API_KEY } });
        const data = await res.json();
        
        if (res.ok) {
            if (data.status === "finished") drawResults(data.document_affinities);
            else if (["processing", "waiting"].includes(data.status)) setTimeout(() => checkStatus(reqId), 2000);
        } else {
            alert("ALERTA DEL MOTOR DE IA: " + data.message);
            resetUI();
        }
    } catch (err) { alert("Fallo de red: " + err.message); resetUI(); }
}

function resetUI() { 
    const btn = document.getElementById('btnUpload');
    if(btn) btn.disabled = false; 
    const box = document.getElementById('loadingBox');
    if(box) box.classList.add('d-none'); 
}

// --- 6. DIBUJAR CHART Y TABLA ACADÉMICA ---
function drawResults(affinities) {
    if (!googleChartsReady) { setTimeout(() => drawResults(affinities), 500); return; }
    resetUI();
    
    lastAffinitiesData = affinities;
    
    const dResults = document.getElementById('dynamicResults');
    if(dResults) dResults.classList.remove('d-none');
    const placeholder = document.getElementById('resultsPlaceholder');
    if(placeholder) placeholder.classList.add('d-none');
    
    // ENCENDEMOS LOS BOTONES Y LES QUITAMOS EL GRIS (El arreglo final)
    const btnReport = document.getElementById('btnFullReport');
    if(btnReport) {
        btnReport.removeAttribute('disabled');
        btnReport.classList.remove('btn-secondary');
        btnReport.classList.add('btn-primary');
        btnReport.title = ""; 
    }

    const btnExport = document.getElementById('btnExportResults');
    if(btnExport) {
        btnExport.removeAttribute('disabled');
        btnExport.classList.remove('btn-secondary');
        btnExport.classList.add('btn-success');
        btnExport.title = ""; 
    }
    
    const tableBody = document.getElementById('fullReportTableBody');
    if(!tableBody) return; 
    tableBody.innerHTML = ''; 
    
    const allResults = [...affinities].sort((a, b) => String(a.id_target).localeCompare(String(b.id_target), undefined, {numeric: true}));
    
    const nodeCount = document.getElementById('dynamicNodeCount');
    if(nodeCount) nodeCount.innerText = `${allResults.length} Nodos`;

    const isDark = document.documentElement.getAttribute('data-bs-theme') === 'dark';
    const axisTextColor = isDark ? '#cbd5e1' : '#334155';

    // 1. GRÁFICA AZUL: Afinidad Relativa 
    var dataAzul = new google.visualization.DataTable();
    dataAzul.addColumn('string', 'Concepto');
    dataAzul.addColumn('number', 'Afinidad Relativa');

    // 2. GRÁFICA ROJA: Contraste entre Absoluta y Referencia
    var dataRoja = new google.visualization.DataTable();
    dataRoja.addColumn('string', 'Concepto');
    dataRoja.addColumn('number', 'Afinidad Absoluta (Documento)');
    dataRoja.addColumn('number', 'Afinidad de Referencia (Patrón)');

    allResults.forEach(item => {
        const isSuperMatch = item.relative_affinity_value > 1;
        
        const absRaw = Number(item.absolute_affinity || 0);
        const refRaw = Number(item.reference_affinity || 0);
        const relRaw = Number(item.relative_affinity_value || 0);
        const pctRaw = Number(item.affinity_value || 0);

        tableBody.innerHTML += `
            <tr>
                <td class="ps-4 fw-bold text-primary"><i class="bi bi-bezier2"></i> ${item.id_target}</td>
                <td class="text-end font-monospace text-muted">${absRaw.toFixed(6)}</td>
                <td class="text-end font-monospace text-warning">${refRaw.toFixed(6)}</td>
                <td class="text-end font-monospace fw-bold ${isSuperMatch ? 'text-success' : 'text-primary'}">${relRaw.toFixed(4)}</td>
                <td class="text-end font-monospace text-danger pe-4">${pctRaw.toFixed(2)}%</td>
            </tr>
        `;

        dataAzul.addRow([String(item.id_target), relRaw]);
        dataRoja.addRow([String(item.id_target), absRaw, refRaw]);
    }); 
    
    const dynamicHeight = Math.max(600, allResults.length * 28);

    currentOptionsAzul = {
        height: dynamicHeight, 
        colors: ['steelblue'],
        legend: { position: 'none' },
        chartArea: { width: '80%', height: '95%', top: 20, left: '15%' },
        hAxis: { minValue: 0, textStyle: { color: axisTextColor } },
        vAxis: { textStyle: { color: axisTextColor, fontSize: 11 }, showTextEvery: 1 },
        backgroundColor: 'transparent'
    };

    currentOptionsRoja = {
        height: dynamicHeight,
        colors: ['crimson', 'orange'], 
        legend: { position: 'top', textStyle: { color: axisTextColor } },
        chartArea: { width: '80%', height: '95%', top: 40, left: '15%' },
        hAxis: { minValue: 0, textStyle: { color: axisTextColor } },
        vAxis: { textStyle: { color: axisTextColor, fontSize: 11 }, showTextEvery: 1 },
        backgroundColor: 'transparent'
    };

    currentDataAzul = dataAzul;
    currentDataRoja = dataRoja;

    const divRel = document.getElementById('fullRelativeChart');
    const divPct = document.getElementById('fullPercentageChart');
    
    if(divRel && divPct) {
        chartRelGlobal = new google.visualization.BarChart(divRel);
        chartPctGlobal = new google.visualization.BarChart(divPct);

        const activeTab = document.querySelector('#modalTabs .active').id;
        if(activeTab === 'graph-rel-tab') chartRelGlobal.draw(currentDataAzul, currentOptionsAzul);
        if(activeTab === 'graph-pct-tab') chartPctGlobal.draw(currentDataRoja, currentOptionsRoja);
    }

    // --- LÓGICA DEL DONUT TOP 10 ---
    affinities.sort((a, b) => b.affinity_value - a.affinity_value);
    const topResults = affinities.filter(a => a.affinity_value > 0).slice(0, 10);

    const legendContainer = document.getElementById('customLegendContainer');
    const donutChartDiv = document.getElementById('googleDonutChart');
    
    if (!legendContainer || !donutChartDiv) return;

    if (topResults.length === 0) {
        legendContainer.innerHTML = "<p class='text-center fs-5'>No se detectó afinidad en el documento.</p>";
        donutChartDiv.innerHTML = ""; return;
    }

    var dataTable = new google.visualization.DataTable();
    dataTable.addColumn('string', 'Concepto'); 
    dataTable.addColumn('number', 'Distribución');
    topResults.forEach(item => dataTable.addRow([`Concepto ${item.id_target}`, item.affinity_value]));

    var optionsTop10 = {
        pieHole: 0.45, colors: BRAND_COLORS, legend: 'none', pieSliceText: 'percentage',
        chartArea: { width: '90%', height: '90%' }, backgroundColor: 'transparent', 
        pieSliceBorderColor: isDark ? '#1e293b' : '#ffffff', tooltip: { trigger: 'focus' }, 
        enableInteractivity: true, pieSliceTextStyle: { color: '#ffffff', bold: true }
    };
    var chartTop10 = new google.visualization.PieChart(donutChartDiv);
    chartTop10.draw(dataTable, optionsTop10);

    legendContainer.innerHTML = '';
    topResults.forEach((item, index) => {
        const color = BRAND_COLORS[index % BRAND_COLORS.length];
        const pct = (item.affinity_value || 0).toFixed(1); 
        const rawPerf = (item.relative_affinity_value || 0) * 100;
        const perfText = rawPerf.toFixed(1); 
        const barWidth = Math.min(rawPerf, 100).toFixed(1);
        const isSuperMatch = rawPerf > 100;
        
        const barStyle = isSuperMatch 
            ? `width: 100%; background-color: ${color}; background-image: linear-gradient(45deg,rgba(255,255,255,.15) 25%,transparent 25%,transparent 50%,rgba(255,255,255,.15) 50%,rgba(255,255,255,.15) 75%,transparent 75%,transparent); background-size: 1rem 1rem;` 
            : `width: ${barWidth}%; background-color: ${color};`;

        legendContainer.innerHTML += `
            <div class="col-md-6 mb-3">
                <div class="legend-card">
                    <div class="color-indicator" style="background-color: ${color};"></div>
                    <div class="flex-grow-1">
                        <div class="d-flex justify-content-between align-items-center mb-1">
                            <span class="fw-bold" style="font-size:0.9rem;"><i class="bi bi-bezier2"></i> Nodo ${item.id_target}</span>
                            <span style="color:${color};font-weight:bold;font-size:0.9rem;">${pct}%</span>
                        </div>
                        <div class="progress bg-body-secondary mb-1" style="height:8px; border-radius: 4px;">
                            <div class="progress-bar ${isSuperMatch ? 'progress-bar-striped progress-bar-animated' : ''}" style="${barStyle}"></div>
                        </div>
                        <div class="text-end" style="font-size:0.75rem;">
                            <span class="text-muted">Afinidad Relativa: <strong class="${isSuperMatch ? 'text-success' : 'text-light'}">${perfText}%</strong></span>
                        </div>
                    </div>
                </div>
            </div>`;
    });
}

// --- 7. SISTEMA DE INTERNACIONALIZACIÓN (i18n) ---
function setLanguage(lang) {

    localStorage.setItem('language', lang);
    const displaySpan = document.getElementById('currentLangDisplay');
    if(displaySpan) {
        displaySpan.innerText = lang.toUpperCase();
    }

    const textElements = document.querySelectorAll('.lang-text');
    textElements.forEach(el => {
        const translation = el.getAttribute(`data-${lang}`);
        if (translation) {
            el.innerText = translation;
        }
    });

    const phElements = document.querySelectorAll('.lang-ph');
    phElements.forEach(el => {
        const translation = el.getAttribute(`data-ph-${lang}`);
        if (translation) {
            el.placeholder = translation;
        }
    });

    const titleElements = document.querySelectorAll('.lang-title');
    titleElements.forEach(el => {
        const translation = el.getAttribute(`data-title-${lang}`);
        if (translation) {
            el.title = translation;
        }
    });
}

function toggleLanguage() {
    const currentLang = localStorage.getItem('language') || 'es';
    const newLang = currentLang === 'es' ? 'en' : 'es';
    setLanguage(newLang);
}

document.addEventListener('DOMContentLoaded', () => {
    const savedLang = localStorage.getItem('language') || 'es';
    setLanguage(savedLang);
});