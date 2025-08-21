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
    <title>Image Encrypt Page</title>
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
    background:darkblue;
}

.file-name-display {
    margin-left: 10px;
    color: blue;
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
        <div class="header-center">Image Encryption</div>
        <div class="header-right">
            <button class="theme-toggle" id="themeToggle">
                <i class="fas fa-sun"></i>
            </button>
        </div>
    </header>

 
    <div class="overlay" id="overlay"></div>

    <div class="content-wrapper">
        <h2>Image Encryption</h2>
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

        
        
        <div>
            <button id="encryptBtn" onclick="encryptImage()">🔒 Encrypt Image</button>
        </div>

        <div id="spinner" class="spinner"></div>
        <div id="errorText" class="error"></div>

        <div id="resultContainer" class="result-container">
            <h3>Encrypted Image</h3>
            <div class="image-container">
                <img id="encryptedPreview">
            </div>
            <button onclick="downloadEncrypted()">📥 Download Encrypted</button>
            

            <!-- Change this section -->
<div class="key-group">
    <h3>🔑 Encryption Key</h3>  <!-- Changed from "Generate Key" -->
    <textarea id="keyOutput" readonly></textarea>
    <button class="copy-btn" onclick="copyKey()">📋 Copy</button>
    
</div>

    </div>
    
        <script> 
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

    // Fix the try-catch block in encryptImage() function
async function encryptImage() {
    const imageInput = document.getElementById('imageInput');
    const errorText = document.getElementById('errorText');  // Changed: Remove key reference
    const spinner = document.getElementById('spinner');
    const resultContainer = document.getElementById('resultContainer');

    if (!imageInput.files.length) {
        errorText.textContent = 'Please select an image file first';
        return;
    }

    // Clear previous state
    errorText.textContent = '';
    spinner.style.display = 'block';
    resultContainer.style.display = 'none';

    try {
        const formData = new FormData();
        formData.append('image', imageInput.files[0]);

        const response = await fetch("/encrypt", {
            method: 'POST',
            headers: { 'X-CSRFToken': getCSRFToken() },
            body: formData
        });
        
        const result = await response.json();
        
        if (!result.success) {
            throw new Error(result.error || 'Encryption failed');
        }
        
        // Update UI with results
        document.getElementById('encryptedPreview').src = `data:image/png;base64,${result.png}`;
        document.getElementById('keyOutput').value = result.key;  // Set the key from server response
        window.encryptedData = result;
        resultContainer.style.display = 'block';

    } catch (error) {
        errorText.textContent = `Error: ${error.message}`;
    } finally {
        spinner.style.display = 'none';
    }
}
    async function downloadEncrypted() {
    if (!window.encryptedData) {
        alert('No encrypted data available!');
        return;
    }

    try {
        // Create zip file
        const zip = new JSZip();
        zip.file("encrypted.png", window.encryptedData.png, { base64: true });
        zip.file("encrypted.npy", window.encryptedData.npy, { base64: true });
        
        // Generate zip content
        const content = await zip.generateAsync({ type: "blob" });

        // Request file handle
        const handle = await window.showSaveFilePicker({
            suggestedName: 'encrypted.zip',
            types: [{
                description: 'ZIP Files',
                accept: {'application/zip': ['.zip']}
            }]
        });

        // Create writable stream
        const writable = await handle.createWritable();
        await writable.write(content);
        await writable.close();

        alert('File saved successfully!');
    } catch (err) {
        if (err.name !== 'AbortError') {
            console.error('Error saving file:', err);
            alert('Error saving file. Using fallback method.');
            // Fallback to traditional method
            const link = document.createElement('a');
            link.href = URL.createObjectURL(content);
            link.download = 'decrypted_files.zip';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }
    }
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
    </script>
'''
# ====================== ENCRYPTION LOGIC ======================
import numpy as np
from PIL import Image
import pywt
import matplotlib.pyplot as plt
import random
import cv2
import hashlib
import heapq
from skimage import img_as_float
''' ---------------- Func to load img ---------------------'''
def load_image(image_path):
    image = Image.open(image_path).convert('L')
    image_np = np.array(image, dtype=np.float64)
    M, N = image_np.shape
    
    return image_np
'''---------------- Func to show images  ---------------------'''
def show_image_from_array(array, title="Image"):
    array = np.clip(array, 0, 255).astype(np.uint8)
    plt.figure(figsize=(5, 5))
    plt.imshow(array, cmap="gray", aspect="auto")
    plt.axis("off")  # Hide axes for a cleaner view
    plt.title(title)
    plt.show()
'''---------------- Func to reshape 1D Chatic to 2D  ---------------------'''
def reshape_to_matrix(sequence, rows, cols):
    if len(sequence) != rows * cols:
        raise ValueError("Sequence length must be equal to rows * cols")
    matrix = sequence.reshape((rows, cols))  # Convert to NumPy 2D array
    return matrix.tolist()  # Convert to list of lists
'''---------------- Func to find digest/hash value ---------------------'''
def compute_sha3_hash(image_array):
    # Convert array to bytes
    data = image_array.astype(np.uint8).tobytes()
    hash_obj = hashlib.sha3_256(data)
    digest = hash_obj.digest()
    K= list(digest)
    
    bits = ''.join(f"{byte:08b}" for byte in K)  # Format each byte as 8-bit binary
    return K, bits  # Returns (32-byte list, 256-bit binary string)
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

    # Compute param
    maxE = E0.max()
    minE = E0.min()
    param = ((p4 % total_pixels) / total_pixels) * (maxE - minE)

    visited = np.zeros((M, N), dtype=bool)
    traversal_order = []

    # Min-Heap to store nodes by difference (abs(E0 - param))
    heap = []

    # Start traversal from (start_r, start_c)
    visited[start_r, start_c] = True
    traversal_order.append((start_r, start_c))

    # Add all unvisited nodes to a min-heap
    for i in range(M):
        for j in range(N):
            if not visited[i, j]:
                diff = abs(E0[i, j] - param)        # ------------------------------  w   abs()
                heapq.heappush(heap, (diff, i, j))  # Store nodes by difference

    # Process the heap to determine traversal order
    while heap:
        _, r, c = heapq.heappop(heap)  # Get closest node
        if not visited[r, c]:  # Check again in case it was visited
            visited[r, c] = True
            traversal_order.append((r, c))

    return traversal_order

'''---------------- Func for the permutation ---------------------'''
def permute_image(image, traversal_order):
    M, N = image.shape
    # Collect pixel values in the order specified by traversal_order.
    permuted_pixels = [ image[r, c] for (r, c) in traversal_order ]
    # Reshape the list back into an MxN matrix.
    permuted_image = np.array(permuted_pixels).reshape(M, N)
    return permuted_image

    
'''---------------- Func to perform the Diffusion  ---------------------'''
def diffusion_operation(C, E1, E2):
    M, N = C.shape
    C_diffused = np.copy(C).astype(np.uint8)
    E1 = E1.astype(np.uint8)
    E2 = E2.astype(np.uint8)
    
    # Diagonal elements
    for i in range(min(M, N)):
        C_diffused[i, i] ^= E1[i, i] ^ E2[i, i]
                
    # Upper-triangular elements (only when i < M-1)
    for i in range(M):
        for j in range(i+1, N):
            if (i + 1) < M:
                C_diffused[i, j] ^= E1[i, j] ^ E2[i, j] ^ C_diffused[i, j - 1] ^ C_diffused[i + 1, j]
    
    # Lower-triangular-like elements
    for i in range(1, M):
        for j in range(min(i, N - 1)):
            if (j + 1) < N:
                C_diffused[i, j] ^= E1[i, j] ^ E2[i, j] ^ C_diffused[i - 1, j] ^ C_diffused[i, j + 1]
    
    return C_diffused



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

def encrypt_image(image_array):
   
    M,N = image_array.shape
    K,bits_256=compute_sha3_hash(image_array)
       
    p1, p2, p3, p4 = compute_parameters(K)
    # Corrected variable usage
    x_mod = normalize_parameter(p1)
    y_mod = normalize_parameter(p2)
    z_mod = normalize_parameter(p3)  
    X_val, Y_val, Z_val = lorenz_attractor(x_mod, y_mod, z_mod, M*N)
    X=np.array(reshape_to_matrix(X_val, M, N) )   
    Y=np.array(reshape_to_matrix(Y_val, M, N) ) 
    Z=np.array(reshape_to_matrix(Z_val, M, N) ) 
    X_mod = update_chaotic_matrices(X)
    Y_mod = update_chaotic_matrices(Y) 
    Z_mod = update_chaotic_matrices(Z)   
    traversal_order = random_graph_traversal(X_mod, p4)    
    # Permuted image 
    permuted_image = permute_image(image_array, traversal_order)    
    # cyper image
    encrypted_image_1 = diffusion_operation(permuted_image, Y_mod, Z_mod)   
    return encrypted_image_1.astype(np.uint8),bits_256


# ====================== ROUTES ======================
@app.route('/')
def home():
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(16)
    return render_template_string(html_template, csrf_token=session['csrf_token'])

@app.route('/preview', methods=['POST'])
def preview_file():
    try:
        if 'file' not in request.files:
            return jsonify(success=False, error="No file uploaded")
            
        file = request.files['file']
        if file.filename == '':
            return jsonify(success=False, error="No selected file")

        image_array = None
        
        # Process TIFF files
        if file.filename.lower().endswith(('.tif', '.tiff')):
            img = Image.open(file.stream)
            if img.mode not in ['L', 'RGB', 'RGBA']:
                img = img.convert('L')
            image_array = np.array(img)
            
        # Process NPY files
        elif file.filename.lower().endswith('.npy'):
            try:
                image_array = np.load(file.stream)
            except:
                return jsonify(success=False, error="Invalid NPY file format")
            
            if image_array.ndim not in [2, 3]:
                return jsonify(success=False, error="NPY file must be 2D or 3D array")
                
            # Normalize and convert to uint8
            if image_array.size == 0:
                return jsonify(success=False, error="Empty NPY file")
                
            if image_array.min() != image_array.max():
                image_array = (image_array - image_array.min()) * (255.0 / (image_array.max() - image_array.min()))
            image_array = image_array.astype(np.uint8)

        # Process other image types
        else:
            try:
                img = Image.open(file.stream)
                if img.mode not in ['L', 'RGB', 'RGBA']:
                    img = img.convert('L')
                image_array = np.array(img)
            except:
                return jsonify(success=False, error="Unsupported image format")

        # Convert to PNG
        img_buffer = io.BytesIO()
        if image_array.ndim == 2:
            Image.fromarray(image_array).save(img_buffer, format='PNG')
        elif image_array.shape[2] == 3:
            Image.fromarray(image_array, 'RGB').save(img_buffer, format='PNG')
        elif image_array.shape[2] == 4:
            Image.fromarray(image_array, 'RGBA').save(img_buffer, format='PNG')
        else:
            return jsonify(success=False, error="Unsupported color channels")

        return jsonify(
            success=True,
            preview=base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        )

    except Exception as e:
        return jsonify(success=False, error=str(e))
@app.route("/encrypt", methods=["POST"])
def handle_encryption():
    if 'image' not in request.files:
        return jsonify(success=False, error="No image uploaded"), 400
    
    file = request.files['image']
    _, ext = os.path.splitext(file.filename)
    temp_path = f"temp_{secrets.token_hex(8)}{ext}"
    file.save(temp_path)
    
    try:
        original = load_image(temp_path)
        encrypted,K = encrypt_image(original)
        
        # Direct conversion to uint8 (no need for % 256)
        encrypted_normalized = encrypted.astype(np.uint8)
        
        png_buffer = io.BytesIO()
        Image.fromarray(encrypted_normalized).save(png_buffer, format="PNG")
        
        return jsonify(
            success=True,
            png=base64.b64encode(png_buffer.getvalue()).decode(),
            key=K
        )
        
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == '__main__':
    app.run(debug=True)