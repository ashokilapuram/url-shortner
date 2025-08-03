import json
import re
import string
import random
import threading
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, redirect, abort
from urllib.parse import urlparse

main_bp = Blueprint('main', __name__)

# In-memory storage for URL mappings
# Using thread-safe dictionary for concurrent access
url_mappings = {}
click_counts = {}
creation_timestamps = {}
lock = threading.Lock()

def generate_short_code():
    """Generate a random 6-character alphanumeric short code."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(6))

def is_valid_url(url):
    """Validate if the provided URL is valid."""
    if not url or not url.strip():
        return False
    
    try:
        result = urlparse(url.strip())
        # Must have both scheme and netloc, and scheme must be http or https
        return (result.scheme in ['http', 'https'] and 
                result.netloc and 
                '.' in result.netloc)
    except:
        return False

def get_unique_short_code():
    """Generate a unique short code that doesn't already exist."""
    while True:
        short_code = generate_short_code()
        with lock:
            if short_code not in url_mappings:
                return short_code

@main_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "message": "URL Shortener service is running"})

@main_bp.route('/api/shorten', methods=['POST'])
def shorten_url():
    """Shorten a URL endpoint."""
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({"error": "URL is required"}), 400
        
        original_url = data['url'].strip()
        
        # Validate URL
        if not is_valid_url(original_url):
            return jsonify({"error": "Invalid URL provided"}), 400
        
        # Generate unique short code
        short_code = get_unique_short_code()
        
        # Store the mapping
        with lock:
            url_mappings[short_code] = original_url
            click_counts[short_code] = 0
            creation_timestamps[short_code] = datetime.now(timezone.utc).isoformat()
        
        short_url = f"http://localhost:5000/{short_code}"
        
        return jsonify({
            "short_code": short_code,
            "short_url": short_url
        }), 201
        
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500

@main_bp.route('/<short_code>', methods=['GET'])
def redirect_to_original(short_code):
    """Redirect to original URL endpoint."""
    with lock:
        if short_code not in url_mappings:
            abort(404)
        
        # Increment click count
        click_counts[short_code] += 1
        
        original_url = url_mappings[short_code]
    
    return redirect(original_url, code=302)

@main_bp.route('/api/stats/<short_code>', methods=['GET'])
def get_stats(short_code):
    """Get analytics for a short code endpoint."""
    with lock:
        if short_code not in url_mappings:
            return jsonify({"error": "Short code not found"}), 404
        
        original_url = url_mappings[short_code]
        clicks = click_counts[short_code]
        created_at = creation_timestamps[short_code]
    
    return jsonify({
        "url": original_url,
        "clicks": clicks,
        "created_at": created_at
    })

@main_bp.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Not found"}), 404

@main_bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500 