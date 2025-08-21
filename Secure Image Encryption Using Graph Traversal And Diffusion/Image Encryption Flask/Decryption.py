import os
import io
import base64
import zipfile
import secrets
import numpy as np
from flask import Flask, render_template_string, request, jsonify, send_file, session
from PIL import Image

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # Random secret key

# ====================== HTML TEMPLATE ======================
html_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
     <meta name="csrf-token" content="{{ csrf_token }}">
    <title>Decryption</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
 <script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
    <style>
        :root {
            --bg-color: #ffffff;
            --text-color: #333;
            --accent-color: #4a90e2;
            --card-bg: #f5f5f5;
            --border-color: #666;
            --arrow-bg: #f5f5f5;
            --arrow-color: #333;
            --button-bg: #007bff;
            --button-hover: #0056b3;
        }

        .dark-mode {
            --bg-color: #1a1a1a;
            --text-color: #f5f5f5;
            --accent-color: #6eb5ff;
            --card-bg: #2d2d2d;
            --border-color: #404040;
            --arrow-bg: #404040;
            --arrow-color: #f5f5f5;
            --button-bg: #0d6efd;
            --button-hover: #0b5ed7;
        }

        /* Header Styles */
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px;
            background-color: var(--card-bg);
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            position: relative;
        }

        .header-center {
            font-size: 24px;
            font-weight: 600;
        }

        .theme-toggle {
            background: none;
            border: none;
            cursor: pointer;
            font-size: 24px;
            color: var(--text-color);
            transition: transform 0.3s ease;
            margin-left: 15px;
        }

        .theme-toggle:hover {
            transform: rotate(20deg);
        }

        .hamburger-menu {
            display: flex;
            flex-direction: column;
            cursor: pointer;
            padding: 10px;
            z-index: 1000;
        }

        .hamburger-line {
            width: 25px;
            height: 3px;
            background-color: var(--text-color);
            margin: 3px 0;
            transition: all 0.3s ease;
        }

        .hamburger-menu.active .hamburger-line:nth-child(1) {
            transform: rotate(-45deg) translate(-5px, 6px);
        }

        .hamburger-menu.active .hamburger-line:nth-child(2) {
            opacity: 0;
        }

        .hamburger-menu.active .hamburger-line:nth-child(3) {
            transform: rotate(45deg) translate(-5px, -6px);
        }

        .mobile-menu {
            position: fixed;
            top: 0;
            left: -100%;
            width: 250px;
            height: 100vh;
            background-color: var(--card-bg);
            box-shadow: 2px 0 10px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
            z-index: 999;
            padding-top: 80px;
        }

        .mobile-menu.active {
            left: 0;
        }

        .mobile-menu ul {
            list-style: none;
            padding: 0;
            margin: 0;
        }

        .mobile-menu li {
            padding: 15px 20px;
            border-bottom: 1px solid var(--border-color);
        }

        .mobile-menu a {
            text-decoration: none;
            color: var(--text-color);
            font-size: 18px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .mobile-menu a i {
            width: 20px;
            text-align: center;
        }

        .mobile-menu a:hover {
            color: var(--accent-color);
        }

        .overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.5);
            z-index: 998;
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s ease;
        }

        .overlay.active {
            opacity: 1;
            visibility: visible;
        }

        /* Main Content Styles */
        body {
            font-family: 'Poppins', Arial, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            transition: all 0.3s ease;
            margin: 0;
            padding: 20px 10px;
        }

        .content-wrapper {
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }

        .image-container {
            border: 2px dashed var(--border-color);
            padding: 20px;
            text-align: center;
            margin: 20px 0;
            border-radius: 8px;
        }

        #preview, #encryptedPreview {
            max-width: 100%;
            max-height: 300px;
            margin-top: 20px;
        }

        button:not(.theme-toggle) {
            background-color: var(--button-bg);
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            margin: 5px;
            transition: background-color 0.3s;
        }

        button:hover:not(.theme-toggle) {
            background-color: var(--button-hover);
        }

        #keyOutput {
            width: 100%;
            height: 100px;
            margin: 20px 0;
            padding: 10px;
            background-color: var(--bg-color);
            color: var(--text-color);
            border: 1px solid var(--border-color);
            border-radius: 5px;
            resize: vertical;
        }

        .key-group {
            position: relative;
            margin: 20px 0;
        }

        .copy-btn {
            position: absolute;
            right: 0;
            top: 50%;
            transform: translateY(98%);
        }

        .error-message {
            white-space: pre-wrap;
            text-align: left;
            max-width: 400px;
            margin: 10px auto;
            color: #dc3545;
        }

        input[type="file"] {
            width: 100%;
            margin: 20px 0;
            padding: 10px;
            border: 1px solid var(--border-color);
            border-radius: 5px;
            background-color: var(--bg-color);
            color: var(--text-color);
        }

        /* New styles for spinner and result container */
        .spinner {
            border: 4px solid rgba(0, 0, 0, 0.1);
            width: 36px;
            height: 36px;
            border-radius: 50%;
            border-left-color: var(--button-bg);
            animation: spin 1s linear infinite;
            display: none;
            margin: 20px auto;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .result-container {
            margin-top: 20px;
            display: none;
        }

        .error {
            color: #ff0000;
            margin-top: 10px;
        }


.custom-file-button {
    background: blue;
    color: white;
    padding: 10px 20px;
    border-radius: 5px;
    cursor: pointer;
    transition: background 0.3s;
    display: inline-block;
}

.custom-file-button:hover {
    background: darkblue;
}

.file-name-display {
    margin-left: 10px;
    color: #666;
}

/* Hide default input */
input[type="file"] {
    display: none;
}
    </style>
</head>
<body>
    <header>
        <div class="hamburger-menu" id="hamburgerMenu">
            <div class="hamburger-line"></div>
            <div class="hamburger-line"></div>
            <div class="hamburger-line"></div>
        </div>
        <div class="header-center">Image Decryption</div>
        <div class="header-right">
            <button class="theme-toggle" id="themeToggle">
                <i class="fas fa-sun"></i>
            </button>
        </div>
    </header>

 
    <div class="overlay" id="overlay"></div>

    <div class="content-wrapper">
        <h2>Image Decryption</h2>
         <input type="file" id="imageInput" accept="image/*,.npy,.tif,.tiff,.jpeg,.webp" hidden
       onchange="document.getElementById('fileNameDisplay').textContent = 
                this.files[0]?.name.replace(/\.[^/.]+$/, '') || ''">
        <label for="imageInput" class="custom-file-button">
        Choose File
        </label>
    <span id="fileNameDisplay"></span>

        <div class="image-container">
            <img id="preview">
        </div>

        <div class="key-group">
            <h3 placeholder="Enter 256 key bit">🔑 Secret Key</h3>
            <textarea id="keyOutput" ></textarea>
            <button class="copy-btn" onclick="copyKey()">📋 Copy</button>
        </div>
        
        <div>
            <button id="encryptBtn" onclick="encryptImage()">🔓 Decrypt Image</button>
        </div>

        <div id="spinner" class="spinner"></div>
        <div id="errorText" class="error"></div>

        <div id="resultContainer" class="result-container">
            <h3>🔓 Decrypted Image</h3>
            <div class="image-container">
                <img id="encryptedPreview">
            </div>
            <button onclick="downloadEncrypted()">📥 Send</button>
        </div>
    </div>
        <script>
        // Add CSRF token handling
        // Add CSRF token handling
    function getCSRFToken() {
        return document.querySelector('meta[name="csrf-token"]').content;
    }

    // Modified file input handler
    document.getElementById('imageInput').addEventListener('change', function(e) {
        const file = e.target.files[0];
        const previewImg = document.getElementById('preview');
        const errorText = document.getElementById('errorText');
        const spinner = document.getElementById('spinner');
        
        if (!file) return;

        // Reset preview
        previewImg.src = '';
        errorText.textContent = '';
        spinner.style.display = 'block';

        const formData = new FormData();
        formData.append('file', file);

        fetch('/preview', {
            method: 'POST',
            headers: {
                'X-CSRFToken': getCSRFToken()
            },
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            spinner.style.display = 'none';
            if (data.success) {
                previewImg.src = 'data:image/png;base64,' + data.preview;
            } else {
                errorText.textContent = data.error || 'Preview generation failed';
            }
        })
        .catch(error => {
            spinner.style.display = 'none';
            errorText.textContent = 'Error processing file';
        });
       
    });



        function generateKey() {
            let key = '';
            for (let i = 0; i < 256; i++) {
                key += Math.round(Math.random());
            }
            document.getElementById('keyOutput').value = key;
        }

        function copyKey() {
            const keyField = document.getElementById('keyOutput');
            keyField.select();
            navigator.clipboard.writeText(keyField.value);
        }

    function getCSRFToken() {
        return document.querySelector('meta[name="csrf-token"]').content;
    }

    async function encryptImage() {
        const imageInput = document.getElementById('imageInput');
        const key = document.getElementById('keyOutput').value;
        const errorText = document.getElementById('errorText');
        const spinner = document.getElementById('spinner');
        const resultContainer = document.getElementById('resultContainer');
    
        // Validate inputs
        if (!imageInput.files.length) {
            errorText.textContent = 'Please select an image file first';
            return;
        }
        
        if (!key || key.length !== 256 || !(/^[01]+$/).test(key)) {
            errorText.textContent = 'Please enter a valid 256-bit binary key (only 0s and 1s)';
            return;
        }
        
        // Clear previous state
        errorText.textContent = '';
        spinner.style.display = 'block';
        resultContainer.style.display = 'none';
        
        try {
            // Properly initialize FormData
            const formData = new FormData();
            formData.append('image', imageInput.files[0]);
            formData.append('key', key);

            // Make API request
            const response = await fetch("/encrypt", {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCSRFToken()
                },
                body: formData
            });
            
            const result = await response.json();
            
            if (!result.success) {
                throw new Error(result.error || 'Encryption failed');
            }
            
            // Update UI with results
            document.getElementById('encryptedPreview').src = `data:image/png;base64,${result.png}`;
            window.encryptedData = result;
            resultContainer.style.display = 'block';

        } catch (error) {
            errorText.textContent = `Error: ${error.message}`;
        } finally {
            spinner.style.display = 'none';
        }
    }

    function downloadEncrypted() {
    if (!window.encryptedData) {
        alert('No encrypted data available!');
        return;
    }

    // Create direct download link for PNG
    const link = document.createElement('a');
    link.href = `data:image/png;base64,${window.encryptedData.png}`;
    link.download = 'decrypted.png';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}
        const themeToggle = document.getElementById('themeToggle');
        const body = document.body;
        themeToggle.addEventListener('click', () => {
            body.classList.toggle('dark-mode');
            const icon = themeToggle.querySelector('i');
            body.classList.contains('dark-mode') ?
                icon.classList.replace('fa-sun', 'fa-moon') :
                icon.classList.replace('fa-moon', 'fa-sun');
            localStorage.setItem('darkMode', body.classList.contains('dark-mode'));
        });

        // Load dark mode preference
        if (localStorage.getItem('darkMode') === 'true') {
            body.classList.add('dark-mode');
            themeToggle.querySelector('i').classList.replace('fa-sun', 'fa-moon');
        }

        const hamburgerMenu = document.getElementById('hamburgerMenu');
        const mobileMenu = document.getElementById('mobileMenu');
        const overlay = document.getElementById('overlay');

        hamburgerMenu.addEventListener('click', () => {
            hamburgerMenu.classList.toggle('active');
            mobileMenu.classList.toggle('active');
            overlay.classList.toggle('active');
        });

        overlay.addEventListener('click', () => {
            hamburgerMenu.classList.remove('active');
            mobileMenu.classList.remove('active');
            overlay.classList.remove('active');
        });
        function validateFile(input) {
    if (input.files[0].size > 10 * 1024 * 1024) { // 10MB limit
        alert('File size exceeds 10MB limit');
        input.value = '';
    }
}
    </script>
'''
# ====================== Decryption LOGIC ======================

import numpy as np
from PIL import Image
import pywt
import matplotlib.pyplot as plt
import random
import cv2
import hashlib
import heapq
import numpy as np
from skimage import img_as_float
''' ---------------- Func to load img ---------------------'''
def load_image(image_path):
    image = Image.open(image_path).convert('L')
    image_np = np.array(image, dtype=np.float64)
    M, N = image_np.shape
   
    return image_np
''' ---------------- Func to find the 32 int --------------------- '''
def bits_to_bytes(bits):
    if len(bits) != 256:
        raise ValueError("Input must be a 256-bit binary string.")
    byte_strings = [bits[i:i+8] for i in range(0, 256, 8)]
    return [int(byte_str, 2) for byte_str in byte_strings]
    
'''---------------- Func to find seed values ---------------------'''
def compute_parameters(K):
    p1 = (K[0] ^ K[1]) * (K[2] ^ K[3]) * (K[4] ^ K[5]) * (K[6] ^ K[7])
    p2 = (K[8] ^ K[9]) * (K[10] ^ K[11]) * (K[12] ^ K[13]) * (K[14] ^ K[15])
    p3 = (K[16] ^ K[17]) * (K[18] ^ K[19]) * (K[20] ^ K[21]) * (K[22] ^ K[23])
    p4 = (K[24] * K[25]) * (K[26] * K[27]) * (K[28] * K[29]) * (K[30] * K[31])
    return p1, p2, p3, p4
'''---------------- Func to reduce the seed values ---------------------'''
def normalize_parameter(p):
    while p >= 1:
        p /= 10.0
    return p  # need to round off to get precision as 9 vals alone
'''---------------- Func to reshape 1D Chatic to 2D  ---------------------'''
def reshape_to_matrix(sequence, rows, cols):
    if len(sequence) != rows * cols:
        raise ValueError("Sequence length must be equal to rows * cols")
    matrix = sequence.reshape((rows, cols))  # Convert to NumPy 2D array
    return matrix.tolist()  # Convert to list of lists
'''---------------- Func to generate the lorenz seqs ---------------------'''
def lorenz_attractor(x0, y0, z0, num_steps, dt=0.02, sigma=10, beta=8/3, rho=28):
    x, y, z = x0, y0, z0
    X, Y, Z = [], [], []
    
    for _ in range(num_steps):
        dx = sigma * (y - x) * dt
        dy = (x * (rho - z) - y) * dt
        dz = (x * y - beta * z) * dt        
        x += dx
        y += dy
        z += dz        
        X.append(x)
        Y.append(y)
        Z.append(z)
    
    return np.array(X), np.array(Y), np.array(Z)


'''---------------- Func to perform the Graph traversal ---------------------'''
def random_graph_traversal(E0, p4):
    M, N = E0.shape
    total_pixels = M * N
    I = p4 % total_pixels
    start_r = I // N  # 0-indexed row
    start_c = I % N   # 0-indexed column
    maxE = E0.max()
    minE = E0.min()
    param = ((p4 % total_pixels) / total_pixels) * (maxE - minE)
    visited = np.zeros((M, N), dtype=bool)
    traversal_order = []
    heap = []
    visited[start_r, start_c] = True
    traversal_order.append((start_r, start_c))
    for i in range(M):
        for j in range(N):
            if not visited[i, j]:
                diff = abs(E0[i, j] - param)         # ------------------------------  w   abs()
                heapq.heappush(heap, (diff, i, j))  # Store nodes by difference
    while heap:
        _, r, c = heapq.heappop(heap)  # Get closest node
        if not visited[r, c]:  # Check again in case it was visited
            visited[r, c] = True
            traversal_order.append((r, c))

    return traversal_order

'''---------------- Func for reverse permutaion  ---------------------'''
def inverse_permute_image(permuted_image, traversal_order):
    M, N = permuted_image.shape
    
    recovered_image = np.zeros((M, N), dtype=permuted_image.dtype)
    # Flatten the permuted image in row-major order.
    flat_permuted = permuted_image.flatten()
    for i, (r, c) in enumerate(traversal_order):
        recovered_image[r, c] = flat_permuted[i]

    return recovered_image
'''---------------- Func to perform the Reverse Diffusion  ---------------------'''
def inverse_diffusion_operation(C_diffused, E1, E2):
    M, N = C_diffused.shape
    C_recovered = np.copy(C_diffused).astype(np.uint8)
    E1 = E1.astype(np.uint8)
    E2 = E2.astype(np.uint8)

    for i in range(M-1, 0, -1):  # from M-1 down to 1
        for j in range(min(i, N - 1) - 1, -1, -1):
            if (j + 1) < N:
                C_recovered[i, j] ^= E1[i, j] ^ E2[i, j] ^ C_recovered[i - 1, j] ^ C_recovered[i, j + 1]
    for i in range(M-2, -1, -1):  # from M-2 down to 0
        for j in range(N-1, i, -1):  # j from N-1 down to i+1
            C_recovered[i, j] ^= E1[i, j] ^ E2[i, j] ^ C_recovered[i, j - 1] ^ C_recovered[i + 1, j]
    for i in range(min(M, N)-1, -1, -1):
        C_recovered[i, i] ^= E1[i, i] ^ E2[i, i]
    
    return C_recovered


'''---------------- Func for updation of  Chaotic matrices   ---------------------'''
def update_chaotic_matrices(En):
    max_val=En.max()
    min_val = En.min()
    if min_val < 0:
        En = En + abs(min_val)
    total_En=En.sum()
    epsilon = 1e-10  # Avoid division by zero
    En_mod = En / (total_En - En + epsilon)  
    return En_mod


def decrypt_image(encrypted_image_1, K):
    p1, p2, p3, p4 = compute_parameters(K)
    M, N = encrypted_image_1.shape

    x_mod = normalize_parameter(p1)
    y_mod = normalize_parameter(p2)
    z_mod = normalize_parameter(p3)

    X_val, Y_val, Z_val = lorenz_attractor(x_mod, y_mod, z_mod, M*N)
    
    X = np.array(reshape_to_matrix(X_val, M, N))
    Y = np.array(reshape_to_matrix(Y_val, M, N))
    Z = np.array(reshape_to_matrix(Z_val, M, N))

    X_mod = update_chaotic_matrices(X)
    Y_mod = update_chaotic_matrices(Y)
    Z_mod = update_chaotic_matrices(Z)
    traversal_order = random_graph_traversal(X_mod, p4)
    reverse_diffusion_1 = inverse_diffusion_operation(encrypted_image_1, Y_mod, Z_mod)
    recovered_image = inverse_permute_image(reverse_diffusion_1, traversal_order)
    
    return recovered_image 
# ====================== ROUTES ======================
@app.route('/')
def home():
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(16)
    return render_template_string(html_template, csrf_token=session['csrf_token'])



@app.route('/encrypt', methods=["POST"])
def handle_encryption():
    if 'image' not in request.files:
        return jsonify(success=False, error="No image uploaded"), 400
    
    key_str = request.form.get('key', '')
    if len(key_str) != 256 or not set(key_str) <= {'0', '1'}:
        return jsonify(success=False, error="Invalid 256-bit binary key"), 400
    
    try:
        K = bits_to_bytes(key_str)
    except ValueError:
        return jsonify(success=False, error="Invalid key format"), 400

    file = request.files['image']
    ext = os.path.splitext(file.filename)[1].lower()
    temp_path = f"temp_{secrets.token_hex(8)}{ext}"
    file.save(temp_path)

    try:
        # Load image based on file type
        if ext == '.npy':
            encrypted_image = np.load(temp_path)
            if encrypted_image.ndim != 2:
                return jsonify(success=False, error="NPY file must be 2D array"), 400
            if encrypted_image.dtype != np.uint8:
                encrypted_image = ((encrypted_image - encrypted_image.min()) * 
                                 (255.0 / (encrypted_image.max() - encrypted_image.min()))).astype(np.uint8)
        else:
            encrypted_image = load_image(temp_path)

        # Perform decryption
        decrypted = decrypt_image(encrypted_image, K)
        decrypted_normalized = np.clip(decrypted, 0, 255).astype(np.uint8)

        # Prepare response
        png_buffer = io.BytesIO()
        Image.fromarray(decrypted_normalized).save(png_buffer, format="PNG")
        return jsonify(success=True, png=base64.b64encode(png_buffer.getvalue()).decode())

    except Exception as e:
        return jsonify(success=False, error=str(e)), 500
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.route('/preview', methods=['POST'])
def preview_file():
    try:
        if 'file' not in request.files:
            return jsonify(success=False, error="No file uploaded")
            
        file = request.files['file']
        if file.filename == '':
            return jsonify(success=False, error="No selected file")

        image_array = None
        
        if file.filename.lower().endswith(('.tif', '.tiff')):
            img = Image.open(file.stream)
            if img.mode not in ['L', 'RGB', 'RGBA']:
                img = img.convert('L')
            image_array = np.array(img)
            
        elif file.filename.lower().endswith('.npy'):
            image_array = np.load(file.stream)
            if image_array.ndim == 3 and image_array.shape[2] == 1:
                image_array = image_array.squeeze(axis=2)
            if image_array.dtype != np.uint8:
                image_array = ((image_array - image_array.min()) * 
                             (255.0 / (image_array.max() - image_array.min()))).astype(np.uint8)
            
        else:
            img = Image.open(file.stream)
            if img.mode not in ['L', 'RGB', 'RGBA']:
                img = img.convert('L')
            image_array = np.array(img)

        # Convert to PNG
        img_buffer = io.BytesIO()
        if image_array.ndim == 2:
            Image.fromarray(image_array).save(img_buffer, format='PNG')
        elif image_array.ndim == 3:
            if image_array.shape[2] == 3:
                Image.fromarray(image_array, 'RGB').save(img_buffer, format='PNG')
            elif image_array.shape[2] == 4:
                Image.fromarray(image_array, 'RGBA').save(img_buffer, format='PNG')
            else:
                return jsonify(success=False, error="Unsupported color channels")
        else:
            return jsonify(success=False, error="Invalid array dimensions")

        return jsonify(success=True, preview=base64.b64encode(img_buffer.getvalue()).decode('utf-8'))

    except Exception as e:
        return jsonify(success=False, error=str(e))

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tif', 'tiff', 'npy'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tif', 'tiff', 'npy'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

if __name__ == '__main__':
    app.run(debug=True,port=5001)