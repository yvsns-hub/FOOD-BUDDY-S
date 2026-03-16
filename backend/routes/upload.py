from flask import Blueprint, request, jsonify
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.auth import token_required, admin_required
from utils.image_upload import save_image, delete_image

upload_bp = Blueprint('upload', __name__)

@upload_bp.route('/product-image', methods=['POST'])
@admin_required
def upload_product_image(user):
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image file'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'}), 400
    
    image_url = save_image(file, folder='products', max_width=800)
    
    if image_url:
        return jsonify({'success': True, 'image_url': image_url}), 200
    else:
        return jsonify({'success': False, 'error': 'Invalid image'}), 400

@upload_bp.route('/profile-image', methods=['POST'])
@token_required
def upload_profile_image(user):
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image file'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'}), 400
    
    image_url = save_image(file, folder='profiles', max_width=400)
    
    if image_url:
        # Update user profile
        from models.user import User
        
        # Delete old image
        old_user = User.find_by_id(str(user['_id']))
        if old_user and old_user.get('profile_image'):
            delete_image(old_user['profile_image'])
        
        # Update with new image
        User.update(str(user['_id']), {'profile_image': image_url})
        
        return jsonify({'success': True, 'image_url': image_url}), 200
    else:
        return jsonify({'success': False, 'error': 'Invalid image'}), 400

@upload_bp.route('/delete', methods=['DELETE'])
@admin_required
def delete_uploaded_image(user):
    image_path = request.args.get('path')
    
    if not image_path:
        return jsonify({'success': False, 'error': 'path required'}), 400
    
    success = delete_image(image_path)
    
    if success:
        return jsonify({'success': True}), 200
    else:
        return jsonify({'success': False, 'error': 'Failed to delete'}), 500