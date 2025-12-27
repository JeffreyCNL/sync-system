import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Socket, io } from 'socket.io-client';
import ReactQuill, { UnprivilegedEditor } from 'react-quill';
import { DeltaStatic } from 'quill';
import 'react-quill/dist/quill.snow.css';
import { Document, DocumentState, TextChangeData, UserJoinedData, Delta } from '../types';
import './DocumentEditor.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';
const SOCKET_URL = process.env.REACT_APP_SOCKET_URL || 'http://localhost:5000';

function DocumentEditor() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [title, setTitle] = useState<string>('');
  const [content, setContent] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [saving, setSaving] = useState<boolean>(false);
  const [connectedUsers, setConnectedUsers] = useState<string[]>([]);
  const [version, setVersion] = useState<number>(0);
  const socketRef = useRef<Socket | null>(null);
  const quillRef = useRef<ReactQuill>(null);
  const isRemoteChangeRef = useRef<boolean>(false);

  useEffect(() => {
    if (!id) return;

    // Initialize socket connection
    socketRef.current = io(SOCKET_URL);

    // Load document
    loadDocument();

    // Socket event handlers
    socketRef.current.on('connect', () => {
      console.log('Connected to server');
      socketRef.current?.emit('join-document', id);
    });

    socketRef.current.on('document-state', (state: DocumentState) => {
      isRemoteChangeRef.current = true;
      setContent(state.content);
      setVersion(state.version);
      isRemoteChangeRef.current = false;
    });

    socketRef.current.on('text-change', (data: TextChangeData) => {
      isRemoteChangeRef.current = true;
      if (quillRef.current) {
        const quill = quillRef.current.getEditor();
        quill.updateContents(data.delta as DeltaStatic, 'api');
      }
      isRemoteChangeRef.current = false;
    });

    socketRef.current.on('user-joined', (data: UserJoinedData) => {
      setConnectedUsers(data.users);
    });

    socketRef.current.on('user-left', (data: UserJoinedData) => {
      setConnectedUsers(data.users);
    });

    return () => {
      if (socketRef.current) {
        socketRef.current.emit('leave-document', id);
        socketRef.current.disconnect();
      }
    };
  }, [id]);

  const loadDocument = async (): Promise<void> => {
    if (!id) return;

    try {
      const response = await axios.get<Document>(`${API_URL}/documents/${id}`);
      setTitle(response.data.title);
      setContent(response.data.content || '');
      setLoading(false);
      
      // Set initial document state in manager
      if (socketRef.current && socketRef.current.connected) {
        socketRef.current.emit('join-document', id);
      }
    } catch (error: any) {
      console.error('Error loading document:', error);
      if (error.response?.status === 404) {
        alert('Document not found');
        navigate('/');
      } else {
        alert('Failed to load document');
      }
    }
  };

  const handleTitleChange = async (newTitle: string): Promise<void> => {
    setTitle(newTitle);
    await saveDocument(newTitle, content);
  };

  const handleContentChange = (
    value: string,
    delta: DeltaStatic,
    source: string,
    editor: UnprivilegedEditor
  ): void => {
    if (source === 'user' && !isRemoteChangeRef.current) {
      setContent(value);
      
      // Send change to server
      if (socketRef.current && socketRef.current.connected && delta && delta.ops) {
        socketRef.current.emit('text-change', {
          documentId: id,
          delta: delta,
          version: version
        } as TextChangeData);
        setVersion(prev => prev + 1);
      }
    } else if (source === 'api') {
      // Update content state when receiving remote changes
      setContent(value);
    }
  };

  const saveDocument = async (docTitle: string = title, docContent: string = content): Promise<void> => {
    if (!id) return;

    setSaving(true);
    try {
      await axios.put(`${API_URL}/documents/${id}`, {
        title: docTitle,
        content: docContent
      });
    } catch (error) {
      console.error('Error saving document:', error);
    } finally {
      setSaving(false);
    }
  };

  const modules = {
    toolbar: [
      [{ 'header': [1, 2, 3, false] }],
      ['bold', 'italic', 'underline', 'strike'],
      [{ 'list': 'ordered'}, { 'list': 'bullet' }],
      [{ 'color': [] }, { 'background': [] }],
      ['link'],
      ['clean']
    ],
  };

  if (loading) {
    return (
      <div className="document-editor-container">
        <div className="loading">Loading document...</div>
      </div>
    );
  }

  return (
    <div className="document-editor-container">
      <div className="editor-header">
        <div className="header-left">
          <button className="back-button" onClick={() => navigate('/')}>
            ← Back
          </button>
          <input
            type="text"
            value={title}
            onChange={(e) => handleTitleChange(e.target.value)}
            className="title-input"
            placeholder="Untitled Document"
          />
          {saving && <span className="saving-indicator">Saving...</span>}
        </div>
        <div className="header-right">
          <div className="connected-users">
            <span className="users-label">Users online: {connectedUsers.length}</span>
          </div>
        </div>
      </div>

      <div className="editor-wrapper">
        <ReactQuill
          ref={quillRef}
          theme="snow"
          value={content}
          onChange={handleContentChange}
          modules={modules}
          placeholder="Start typing..."
        />
      </div>
    </div>
  );
}

export default DocumentEditor;

