# Sync System - Collaborative Document Editor

A Google Docs-like collaborative document editor with real-time synchronization. Multiple users can create and edit documents concurrently with live updates.

## Features

- ✅ Create and manage documents
- ✅ Real-time collaborative editing
- ✅ Multiple users editing simultaneously
- ✅ User presence indicators
- ✅ Rich text editing with formatting options
- ✅ Automatic document saving
- ✅ Version conflict resolution

## Tech Stack

### Backend
- **Python** with Flask
- **Flask-SocketIO** for WebSocket real-time communication
- **SQLite** for document storage
- Simple Operational Transform for conflict resolution

### Frontend
- **React** with TypeScript
- **React Router** for navigation
- **Quill** rich text editor
- **Socket.io Client** for real-time updates
- **Axios** for REST API calls

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Node.js (v14 or higher)
- npm or yarn

### Installation

1. Install Python backend dependencies:
```bash
pip install -r requirements.txt
```

2. Install frontend dependencies:
```bash
cd client
npm install
cd ..
```

Or install all at once:
```bash
npm run install-all
```

### Running the Application

#### Option 1: Run both servers separately

Terminal 1 - Backend server:
```bash
cd server
python app.py
```

Terminal 2 - Frontend client:
```bash
cd client
npm start
```

#### Option 2: Run both concurrently (recommended)
```bash
npm run dev
```

Or use the bash script:
```bash
bash start.sh
```

**Note:** If you prefer to use `concurrently`, install it first:
```bash
npm install --save-dev concurrently
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

## Usage

1. **Create a Document**: 
   - On the home page, enter a document title and click "Create Document"

2. **Edit Documents**:
   - Click on any document to open it in the editor
   - Start typing - changes are saved automatically
   - Use the toolbar for formatting (bold, italic, headers, lists, etc.)

3. **Collaborative Editing**:
   - Open the same document in multiple browser tabs/windows
   - Changes from one tab will appear in real-time in other tabs
   - See the number of connected users in the editor header

4. **Manage Documents**:
   - Return to the home page to see all your documents
   - Delete documents by clicking the × button

## Project Structure

```
sync-system/
├── server/
│   ├── app.py              # Flask server and Socket.io setup
│   ├── database.py        # SQLite database operations
│   └── document_manager.py # Real-time document state management
├── client/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DocumentList.tsx    # Document list view
│   │   │   └── DocumentEditor.tsx  # Document editor with real-time sync
│   │   ├── types.ts        # TypeScript type definitions
│   │   ├── App.tsx
│   │   └── index.tsx
│   ├── tsconfig.json
│   └── package.json
├── requirements.txt
├── package.json
└── README.md
```

## How It Works

### Real-time Synchronization
1. When a user opens a document, they connect via WebSocket
2. The server maintains document state (content + version) in memory
3. Each text change is sent as a delta (Quill format) to the server
4. The server applies the change and broadcasts it to all other connected users
5. Version numbers prevent conflicts - if versions don't match, the client receives the current state

### Conflict Resolution
- Simple version-based conflict resolution
- If a client's version doesn't match the server, the client receives the current document state
- For production use, consider implementing proper Operational Transform (OT) or CRDT algorithms

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Document sharing and permissions
- [ ] Comments and suggestions
- [ ] Document history and versioning
- [ ] Better conflict resolution (OT/CRDT)
- [ ] Cursor position sharing
- [ ] User avatars and names
- [ ] Export to PDF/Word

## License

MIT
