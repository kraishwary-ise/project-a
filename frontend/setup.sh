#!/bin/bash

echo "=========================================="
echo "ELD Log Generator - Frontend Setup"
echo "=========================================="

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi

echo "✓ Node.js found: $(node --version)"

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "Error: npm is not installed. Please install npm."
    exit 1
fi

echo "✓ npm found: $(npm --version)"

# Install dependencies
echo ""
echo "Installing dependencies..."
npm install

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file..."
    cat > .env << EOF
VITE_API_URL=http://localhost:8000/api
EOF
    echo "✓ .env file created"
fi

echo ""
echo "=========================================="
echo "✓ Frontend setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Make sure the backend is running on http://localhost:8000"
echo "2. Run: npm run dev"
echo "3. Open: http://localhost:5173"
echo ""

