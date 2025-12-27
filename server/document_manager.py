class DocumentManager:
    def __init__(self, socketio):
        self.socketio = socketio
        self.documents = {}  # documentId -> { content, version, users }
        self.user_documents = {}  # userId -> set of documentIds
    
    def join_document(self, user_id, document_id):
        if document_id not in self.documents:
            self.documents[document_id] = {
                'content': '',
                'version': 0,
                'users': set()
            }
        
        self.documents[document_id]['users'].add(user_id)
        
        if user_id not in self.user_documents:
            self.user_documents[user_id] = set()
        self.user_documents[user_id].add(document_id)
    
    def leave_document(self, user_id, document_id):
        if document_id in self.documents:
            self.documents[document_id]['users'].discard(user_id)
        
        if user_id in self.user_documents:
            self.user_documents[user_id].discard(document_id)
    
    def get_document_users(self, document_id):
        if document_id not in self.documents:
            return []
        return list(self.documents[document_id]['users'])
    
    def get_document_state(self, document_id):
        if document_id not in self.documents:
            return {'content': '', 'version': 0}
        doc = self.documents[document_id]
        return {
            'content': doc['content'],
            'version': doc['version']
        }
    
    def set_document_state(self, document_id, content):
        if document_id not in self.documents:
            self.documents[document_id] = {
                'content': content,
                'version': 0,
                'users': set()
            }
        else:
            doc = self.documents[document_id]
            doc['content'] = content
            doc['version'] += 1
    
    def apply_change(self, document_id, user_id, delta, client_version):
        if document_id not in self.documents:
            return {'success': False, 'error': 'Document not found'}
        
        doc = self.documents[document_id]
        
        # Simple version check - if versions don't match, reject and send current state
        if client_version != doc['version']:
            return {'success': False, 'error': 'Version mismatch'}
        
        # Apply delta to content (simplified - in production, use proper OT or CRDT)
        try:
            doc['content'] = self.apply_delta(doc['content'], delta)
            doc['version'] += 1
            
            return {
                'success': True,
                'delta': delta,
                'version': doc['version']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # Simplified delta application
    # In production, use a proper Operational Transform library
    def apply_delta(self, content, delta):
        if not delta.get('ops') or len(delta['ops']) == 0:
            return content
        
        result = content
        index = 0
        
        for op in delta['ops']:
            if 'retain' in op:
                index += op['retain']
            elif 'insert' in op:
                insert_text = op['insert']
                if isinstance(insert_text, str):
                    result = result[:index] + insert_text + result[index:]
                    index += len(insert_text)
            elif 'delete' in op:
                delete_count = op['delete']
                result = result[:index] + result[index + delete_count:]
        
        return result
    
    def handle_disconnect(self, user_id):
        if user_id in self.user_documents:
            document_ids = list(self.user_documents[user_id])
            
            for document_id in document_ids:
                self.leave_document(user_id, document_id)
                
                # Notify other users
                self.socketio.emit('user-left', {
                    'userId': user_id,
                    'users': self.get_document_users(document_id)
                }, room=document_id)
            
            del self.user_documents[user_id]

