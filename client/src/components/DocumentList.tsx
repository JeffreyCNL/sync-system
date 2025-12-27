import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Document } from '../types';
import './DocumentList.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

function DocumentList() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [newDocTitle, setNewDocTitle] = useState<string>('');
  const [creating, setCreating] = useState<boolean>(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async (): Promise<void> => {
    try {
      const response = await axios.get<Document[]>(`${API_URL}/documents`);
      setDocuments(response.data);
    } catch (error) {
      console.error('Error fetching documents:', error);
    } finally {
      setLoading(false);
    }
  };

  const createDocument = async (): Promise<void> => {
    if (!newDocTitle.trim()) return;
    
    setCreating(true);
    try {
      const response = await axios.post<Document>(`${API_URL}/documents`, {
        title: newDocTitle
      });
      navigate(`/document/${response.data.id}`);
    } catch (error) {
      console.error('Error creating document:', error);
      alert('Failed to create document');
    } finally {
      setCreating(false);
      setNewDocTitle('');
    }
  };

  const deleteDocument = async (id: string, e: React.MouseEvent<HTMLButtonElement>): Promise<void> => {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to delete this document?')) {
      return;
    }

    try {
      await axios.delete(`${API_URL}/documents/${id}`);
      fetchDocuments();
    } catch (error) {
      console.error('Error deleting document:', error);
      alert('Failed to delete document');
    }
  };

  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  if (loading) {
    return (
      <div className="document-list-container">
        <div className="loading">Loading documents...</div>
      </div>
    );
  }

  return (
    <div className="document-list-container">
      <div className="document-list-header">
        <h1>My Documents</h1>
        <div className="create-document-form">
          <input
            type="text"
            placeholder="Document title..."
            value={newDocTitle}
            onChange={(e) => setNewDocTitle(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && createDocument()}
            className="title-input"
          />
          <button 
            onClick={createDocument} 
            disabled={creating || !newDocTitle.trim()}
            className="create-button"
          >
            {creating ? 'Creating...' : 'Create Document'}
          </button>
        </div>
      </div>

      <div className="documents-grid">
        {documents.length === 0 ? (
          <div className="empty-state">
            <p>No documents yet. Create your first document!</p>
          </div>
        ) : (
          documents.map((doc) => (
            <div
              key={doc.id}
              className="document-card"
              onClick={() => navigate(`/document/${doc.id}`)}
            >
              <div className="document-card-header">
                <h3>{doc.title}</h3>
                <button
                  className="delete-button"
                  onClick={(e) => deleteDocument(doc.id, e)}
                  title="Delete document"
                >
                  ×
                </button>
              </div>
              <div className="document-card-meta">
                <span>Updated: {formatDate(doc.updated_at)}</span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default DocumentList;

