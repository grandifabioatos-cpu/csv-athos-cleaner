const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('fileInput');
const processBtn = document.getElementById('processBtn');
const uploadState = document.getElementById('uploadState');
const resultState = document.getElementById('resultState');
const statsGrid = document.getElementById('statsGrid');
const previewTable = document.getElementById('previewTable');
const downloadBtn = document.getElementById('downloadBtn');
const resetBtn = document.getElementById('resetBtn');

let processedBlob = null;
let processedFilename = '';

// Drag & Drop
['dragenter', 'dragover'].forEach(e => dropzone.addEventListener(e, ev => { ev.preventDefault(); dropzone.classList.add('dragover'); }));
['dragleave', 'drop'].forEach(e => dropzone.addEventListener(e, ev => { ev.preventDefault(); dropzone.classList.remove('dragover'); }));
dropzone.addEventListener('drop', e => { const f = e.dataTransfer.files[0]; if(f && f.type === 'text/csv') { fileInput.files = e.dataTransfer.files; handleFileSelect(f.name); }});
fileInput.addEventListener('change', e => { if(e.target.files[0]) handleFileSelect(e.target.files[0].name); });

function handleFileSelect(name) {
    dropzone.querySelector('small').textContent = Selezionato: ;
    dropzone.style.borderColor = 'var(--accent)';
    processBtn.disabled = false;
}

processBtn.addEventListener('click', async () => {
    const file = fileInput.files[0];
    if (!file) return;
    
    const rules = Array.from(document.querySelectorAll('input[name="rules"]:checked')).map(c => c.value).join(',');
    const formData = new FormData();
    formData.append('file', file);
    formData.append('rules', rules);
    
    processBtn.disabled = true;
    processBtn.querySelector('.btn-label').style.display = 'none';
    processBtn.querySelector('.btn-loader').style.display = 'inline';
    
    try {
        const res = await fetch('/api/clean', { method: 'POST', body: formData });
        if (!res.ok) throw new Error((await res.json()).error);
        
        // Estrai stats e preview dagli header
        const stats = JSON.parse(res.headers.get('X-Athos-Stats') || '{}');
        const preview = JSON.parse(res.headers.get('X-Athos-Preview') || '[]');
        processedBlob = await res.blob();
        processedFilename = 'ATHOS_cleaned_' + file.name;
        
        // Renderizza risultati
        renderStats(stats);
        renderPreview(preview);
        
        uploadState.style.display = 'none';
        resultState.style.display = 'block';
        
    } catch(err) {
        alert('Errore Athos: ' + err.message);
        processBtn.disabled = false;
        processBtn.querySelector('.btn-label').style.display = 'inline';
        processBtn.querySelector('.btn-loader').style.display = 'none';
    }
});

function renderStats(stats) {
    const items = [
        { label: 'Righe Originali', value: stats.original_rows },
        { label: 'Duplicati Rimossi', value: stats.duplicates_removed || 0 },
        { label: 'Colonne Pulite', value: stats.spaces_cleaned || 0 },
        { label: 'Date Standardizzate', value: stats.dates_formatted || 0 }
    ];
    statsGrid.innerHTML = items.map(i => 
        '<div class="stat-card"><div class="stat-value">' + i.value + '</div><div class="stat-label">' + i.label + '</div></div>'
    ).join('');
}

function renderPreview(data) {
    if (!data.length) { previewTable.innerHTML = '<p style="color:var(--text-secondary)">Nessuna anteprima disponibile</p>'; return; }
    const headers = Object.keys(data[0]);
    let html = '<table><thead><tr>' + headers.map(h => '<th>' + h + '</th>').join('') + '</tr></thead><tbody>';
    data.forEach(row => {
        html += '<tr>' + headers.map(h => '<td>' + (row[h] ?? '') + '</td>').join('') + '</tr>';
    });
    html += '</tbody></table>';
    previewTable.innerHTML = html;
}

downloadBtn.addEventListener('click', () => {
    if (!processedBlob) return;
    const url = URL.createObjectURL(processedBlob);
    const a = document.createElement('a');
    a.href = url; a.download = processedFilename;
    document.body.appendChild(a); a.click(); a.remove();
    URL.revokeObjectURL(url);
});

resetBtn.addEventListener('click', () => {
    resultState.style.display = 'none';
    uploadState.style.display = 'block';
    fileInput.value = '';
    processBtn.disabled = true;
    dropzone.querySelector('small').textContent = 'Max 10MB • Elaborazione locale sicura';
    dropzone.style.borderColor = '';
    processBtn.querySelector('.btn-label').style.display = 'inline';
    processBtn.querySelector('.btn-loader').style.display = 'none';
    processedBlob = null;
});
