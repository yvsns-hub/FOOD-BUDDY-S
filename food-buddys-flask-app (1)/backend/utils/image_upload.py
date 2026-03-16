import os
from werkzeug.utils import secure_filename
from PIL import Image
import uuid

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
MAX_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_image(file, folder='products', max_width=800):
    if not file or not allowed_file(file.filename):
        return None
    
    # Generate unique filename
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    
    # Create directory if not exists
    upload_folder = os.path.join('backend', 'uploads', folder)
    os.makedirs(upload_folder, exist_ok=True)
    
    filepath = os.path.join(upload_folder, filename)
    
    # Save and resize
    img = Image.open(file)
    
    # Resize maintaining aspect ratio
    if img.width > max_width:
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
    
    # Convert RGBA to RGB if needed
    if img.mode == 'RGBA':
        img = img.convert('RGB')
    
    img.save(filepath, quality=85, optimize=True)
    
    return f"/uploads/{folder}/{filename}"

def delete_image(image_path):
    try:
        if image_path and image_path.startswith('/uploads/'):
            filepath = os.path.join('backend', image_path[1:])
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
    except Exception:
        pass
    return False