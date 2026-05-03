from flask import Blueprint, jsonify, render_template

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/api')
def api_info():
    return jsonify({
        'message': '医院手术室排程系统 API',
        'version': '1.0.0',
        'endpoints': {
            'surgeries': '/api/surgeries',
            'resources': '/api/resources',
            'scheduling': '/api/scheduling',
            'supplies': '/api/supplies',
            'archive': '/api/archive'
        }
    })

@main.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': __import__('datetime').datetime.utcnow().isoformat()
    })
