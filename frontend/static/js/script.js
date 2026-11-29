const form = document.getElementById('uploadForm');
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileNameDisplay = document.getElementById('fileName');
const submitBtn = document.getElementById('submitBtn');
const btnText = submitBtn.querySelector('.btn-text');
const btnLoading = submitBtn.querySelector('.btn-loading');
const loading = document.getElementById('loading');
const result = document.getElementById('result');

// Gestione Drag & Drop
['dragenter', 'dragover'].forEach(eventName => {
    dropZone.addEventListener(eventName, (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });
});

['dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
    });
});

dropZone.addEventListener('drop', (e) => {
    const files = e.dataTransfer.files;
    if (files.length > 0 && files[0].type === 'text/csv') {
        fileInput.files = files;
        updateFileName(files[0].name);
    } else {
        alert('Per favore carica solo file CSV.');
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) updateFileName(e.target.files[0].name);
});

function updateFileName(name) {
    fileNameDisplay.textContent = File selezionato: ;
}

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const file = fileInput.files[0];
    if (!file) { alert('Seleziona un file CSV prima!'); return; }
    
    const checkboxes = document.querySelectorAll('input[name="rules"]:checked');
    const rules = Array.from(checkboxes).map(cb => cb.value).join(',');
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('rules', rules);
    
    // UI Loading State
    submitBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoading.style.display = 'inline';
    loading.style.display = 'block';
    result.style.display = 'none';
    
    try {
        const response = await fetch('/clean', { method: 'POST', body: formData });
        if (!response.ok) throw new Error(await response.text());
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'cleaned_' + file.name;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
        
        loading.style.display = 'none';
        result.style.display = 'block';
        
    } catch (error) {
        loading.style.display = 'none';
        alert('Errore durante la pulizia: ' + error.message);
    } finally {
        submitBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
    }
});
