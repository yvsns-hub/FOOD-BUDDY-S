from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
from datetime import datetime

upi_bp = Blueprint('upi', __name__)

# Store UPI settings in database or file
UPI_SETTINGS = {
    'upi_id': 'yvsns7035@paytm',  # Default
    'qr_image_path': 'backend/uploads/upi_qr.png',
    'updated_at': None
}

@upi_bp.route('/admin/upi-details', methods=['GET'])
def get_upi_details():
    """Get current UPI settings"""
    return jsonify({
        'success': True,
        'upi_id': UPI_SETTINGS.get('upi_id'),
        'updated_at': UPI_SETTINGS.get('updated_at')
    })

@upi_bp.route('/admin/upi-qr', methods=['GET'])
def get_upi_qr():
    """Get UPI QR code image"""
    amount = request.args.get('amount', '')
    qr_path = UPI_SETTINGS.get('qr_image_path')
    
    if os.path.exists(qr_path):
        return send_file(qr_path, mimetype='image/png')
    else:
        # Return placeholder if no QR uploaded
        return jsonify({'error': 'QR not configured'}), 404

@upi_bp.route('/admin/upi-qr/upload', methods=['POST'])
def upload_upi_qr():
    """Upload new UPI QR code"""
    try:
        upi_id = request.form.get('upi_id')
        qr_file = request.files.get('qr_image')
        
        if not upi_id or not qr_file:
            return jsonify({'success': False, 'error': 'UPI ID and QR image required'}), 400
        
        # Save QR image
        filename = secure_filename('upi_qr.png')
        save_path = os.path.join('backend/uploads', filename)
        qr_file.save(save_path)
        
        # Update settings
        UPI_SETTINGS['upi_id'] = upi_id
        UPI_SETTINGS['qr_image_path'] = save_path
        UPI_SETTINGS['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({'success': True, 'message': 'UPI QR updated'}), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500