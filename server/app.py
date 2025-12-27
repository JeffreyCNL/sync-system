from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
import database
from document_manager import DocumentManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})
socketio = SocketIO(app, cors_allowed_origins="http://localhost:3000")

# Initialize database
database.init()

# Initialize document manager
document_manager = DocumentManager(socketio)

# REST API Routes
@app.route('/api/documents', methods=['GET'])
def get_all_documents():
    try:
        documents = database.get_all_documents()
        return jsonify(documents)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/documents/<document_id>', methods=['GET'])
def get_document(document_id):
    try:
        document = database.get_document(document_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        return jsonify(document)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/documents', methods=['POST'])
def create_document():
    try:
        data = request.get_json()
        title = data.get('title', 'Untitled Document')
        content = data.get('content', '')
        document = database.create_document(title, content)
        return jsonify(document)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/documents/<document_id>', methods=['PUT'])
def update_document(document_id):
    try:
        data = request.get_json()
        title = data.get('title')
        content = data.get('content', '')
        document = database.update_document(document_id, title, content)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        # Update in-memory state if document is being edited
        document_manager.set_document_state(document_id, content)
        return jsonify(document)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/documents/<document_id>', methods=['DELETE'])
def delete_document(document_id):
    try:
        success = database.delete_document(document_id)
        if not success:
            return jsonify({'error': 'Document not found'}), 404
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    print(f'User connected: {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    print(f'User disconnected: {request.sid}')
    document_manager.handle_disconnect(request.sid)

@socketio.on('join-document')
def handle_join_document(data):
    document_id = data if isinstance(data, str) else data.get('documentId') or data.get('document_id')
    if not document_id:
        return
    
    join_room(document_id)
    
    # Load document from database if not in memory
    db_doc = database.get_document(document_id)
    if db_doc:
        current_state = document_manager.get_document_state(document_id)
        # Only initialize if document is not already in memory or content differs
        if not current_state.get('content') and current_state.get('version', 0) == 0:
            document_manager.set_document_state(document_id, db_doc.get('content', ''))
    
    document_manager.join_document(request.sid, document_id)
    emit('document-state', document_manager.get_document_state(document_id))
    
    # Notify others about new user
    socketio.emit('user-joined', {
        'userId': request.sid,
        'users': document_manager.get_document_users(document_id)
    }, room=document_id, include_self=False)

@socketio.on('leave-document')
def handle_leave_document(data):
    document_id = data if isinstance(data, str) else data.get('documentId') or data.get('document_id')
    if not document_id:
        return
    
    leave_room(document_id)
    document_manager.leave_document(request.sid, document_id)
    
    # Notify others about user leaving
    socketio.emit('user-left', {
        'userId': request.sid,
        'users': document_manager.get_document_users(document_id)
    }, room=document_id, include_self=False)

@socketio.on('text-change')
def handle_text_change(data):
    document_id = data.get('documentId') or data.get('document_id')
    delta = data.get('delta')
    version = data.get('version')
    
    if not document_id or not delta:
        return
    
    result = document_manager.apply_change(document_id, request.sid, delta, version)
    
    if result.get('success'):
        # Broadcast to all other users in the document
        socketio.emit('text-change', {
            'delta': result['delta'],
            'version': result['version'],
            'userId': request.sid
        }, room=document_id, include_self=False)
    else:
        # Send corrected state if version conflict
        emit('document-state', document_manager.get_document_state(document_id))

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)

