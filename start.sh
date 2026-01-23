#!/bin/bash

# Kill ports if running
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:3000 | xargs kill -9 2>/dev/null

echo "🚀 Starting VentureLogic AI..."

# Start Backend
echo "Starting Backend (Port 8000)..."
source venv/bin/activate
# Run in background
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

# Start Frontend
echo "Starting Frontend (Port 3000)..."
cd frontend
# Run in background
npm run dev &
FRONTEND_PID=$!

echo "✅ System Running!"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "Press CTRL+C to stop."

# Wait for processes
wait $BACKEND_PID $FRONTEND_PID
