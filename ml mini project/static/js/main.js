document.addEventListener('DOMContentLoaded', () => {

    /* --- File Upload Logic --- */
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const uploadBtn = document.getElementById('uploadBtn');
    const trainBtn = document.getElementById('trainBtn');
    const statusMessage = document.getElementById('statusMessage');
    const trainSampleBtn = document.getElementById('trainSampleBtn');
    const loadingOverlay = document.getElementById('loadingOverlay');

    if (uploadArea && fileInput) {
        uploadArea.addEventListener('click', () => fileInput.click());

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            if (e.dataTransfer.files.length) {
                fileInput.files = e.dataTransfer.files;
                handleFileSelect();
            }
        });

        fileInput.addEventListener('change', handleFileSelect);

        function handleFileSelect() {
            if (fileInput.files.length > 0) {
                const file = fileInput.files[0];
                if(file.name.endsWith('.csv')){
                    fileName.textContent = file.name;
                    fileInfo.classList.remove('d-none');
                    uploadBtn.removeAttribute('disabled');
                } else {
                    alert('Please upload a .csv file');
                    fileInput.value = '';
                }
            }
        }

        uploadBtn.addEventListener('click', async () => {
            const formData = new FormData();
            formData.append('file', fileInput.files[0]);

            uploadBtn.innerHTML = 'Uploading...';
            uploadBtn.disabled = true;

            try {
                const response = await fetch('/upload', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();
                
                if (data.error) {
                    statusMessage.innerHTML = `<span class="text-danger">${data.error}</span>`;
                    uploadBtn.innerHTML = 'Upload Data';
                    uploadBtn.disabled = false;
                } else {
                    statusMessage.innerHTML = `<span class="text-success">${data.message}</span>`;
                    uploadBtn.innerHTML = 'Uploaded';
                    trainBtn.removeAttribute('disabled');
                    trainBtn.dataset.path = data.path; // Store path for training
                }
            } catch (err) {
                statusMessage.innerHTML = `<span class="text-danger">Error uploading file.</span>`;
            }
        });

        // Event for training with custom uploaded data
        trainBtn.addEventListener('click', () => triggerTrain(trainBtn.dataset.path));
        
        // Event for training with sample data
        if(trainSampleBtn){
            trainSampleBtn.addEventListener('click', () => triggerTrain('data/flight_data.csv'));
        }
    }

    /* --- Training Logic --- */
    async function triggerTrain(dataPath) {
        if (!dataPath) return;
        
        loadingOverlay.classList.remove('d-none');
        
        try {
            const response = await fetch('/train', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ data_path: dataPath })
            });
            const data = await response.json();
            
            loadingOverlay.classList.add('d-none');
            
            if (data.error) {
                alert("Error training models: " + data.error);
            } else {
                alert("Models trained successfully! Redirecting to dashboard...");
                window.location.href = '/dashboard';
            }
        } catch (err) {
            loadingOverlay.classList.add('d-none');
            alert("Network error during training.");
        }
    }

    /* --- Prediction Logic --- */
    const predictForm = document.getElementById('predictForm');
    const priceOutput = document.getElementById('priceOutput');
    const confidenceMsg = document.getElementById('confidenceMsg');
    const resultCard = document.getElementById('resultCard');

    if (predictForm) {
        predictForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const submitBtn = predictForm.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Predicting...';
            submitBtn.disabled = true;

            const payload = {
                airline: document.getElementById('airline').value,
                date: document.getElementById('date').value,
                source: document.getElementById('source').value,
                destination: document.getElementById('destination').value,
                dep_time: document.getElementById('dep_time').value,
                duration: document.getElementById('duration').value,
                stops: document.getElementById('stops').value
            };

            try {
                const response = await fetch('/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                
                const data = await response.json();
                
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
                
                if (data.success) {
                    priceOutput.textContent = `₹ ${data.price.toLocaleString('en-IN')}`;
                    confidenceMsg.style.display = 'block';
                    resultCard.classList.add('active');
                } else {
                    priceOutput.textContent = 'Error';
                    confidenceMsg.style.display = 'none';
                    alert(data.error);
                }

            } catch (err) {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
                priceOutput.textContent = 'Error';
                alert("Failed to connect to prediction server.");
            }
        });
    }

});
