#!/bin/bash

# Start backend server in background
cd server
python app.py &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 2

# Start frontend client
cd client
npm start &
FRONTEND_PID=$!
cd ..

echo "Backend server started (PID: $BACKEND_PID)"
echo "Frontend client starting (PID: $FRONTEND_PID)"
echo "Press Ctrl+C to stop both servers"

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait

