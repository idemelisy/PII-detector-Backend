# PII Detection API

A sophisticated PII (Personally Identifiable Information) detection API using the Piranha model with FastAPI and API key authentication.

## 🚀 Features

- **Advanced PII Detection**: Uses Piranha ML model for accurate entity recognition
- **API Key Authentication**: Secure access with X-API-Key header
- **GPU Acceleration**: CUDA support for faster processing
- **Public Access**: Cloudflare Tunnel and LocalTunnel support
- **Interactive Docs**: Swagger UI with authentication
- **Real-time Detection**: Detects various PII types (names, addresses, emails, etc.)

## 📋 Prerequisites

- Python 3.10+
- CUDA-capable GPU (optional, falls back to CPU)
- Node.js (for LocalTunnel)
- Cloudflare Tunnel (optional)

## 🛠️ Installation

### 1. Clone and Setup
```bash
cd /home/ide/PII-detector-Backend
activate_mask
```

### 2. Install Dependencies
```bash
# Install FastAPI and Uvicorn in masking_env
uv pip install --python /home/ide/ide/masking_env/bin/python fastapi uvicorn

# Install LocalTunnel (for public access)
npm install localtunnel
```

## 🚀 Running the API

### Method 1: Local Access Only
```bash
cd /home/ide/PII-detector-Backend
activate_mask
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

### Method 2: With Public Access (LocalTunnel)
```bash
# Terminal 1: Start API Server
cd /home/ide/PII-detector-Backend
activate_mask
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start LocalTunnel
cd /home/ide/PII-detector-Backend
activate_mask
npx localtunnel --port 8000
```

### Method 3: With Cloudflare Tunnel
```bash
# Terminal 1: Start API Server
cd /home/ide/PII-detector-Backend
activate_mask
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start Cloudflare Tunnel
cloudflared tunnel --url http://localhost:8000
```

## 🔗 API Endpoints

### Base URLs
- **Local**: http://localhost:8000
- **Public (LocalTunnel)**: https://[random-name].loca.lt
- **Public (Cloudflare)**: https://[random-name].trycloudflare.com

### Available Endpoints
- **Health Check**: `GET /health`
- **Main Page**: `GET /`
- **Swagger UI**: `GET /docs`
- **PII Detection**: `POST /detect-pii`

## 🔐 Authentication

### API Keys
- `test-api-key-123`
- `demo-key-456`

### Usage
```bash
curl -X POST "https://your-url.com/detect-pii" \
  -H "X-API-Key: test-api-key-123" \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here"}'
```

## 🧪 Testing the API

### 1. Health Check
```bash
curl https://your-url.com/health
```
**Expected Response:**
```json
{"status":"healthy"}
```

### 2. PII Detection Test
```bash
curl -X POST "https://your-url.com/detect-pii" \
  -H "X-API-Key: test-api-key-123" \
  -H "Content-Type: application/json" \
  -d '{"text": "My name is John Smith and I live at 123 Main Street, New York"}'
```

**Expected Response:**
```json
{
  "has_pii": true,
  "detected_entities": [
    {
      "type": "BUILDINGNUM",
      "startOffset": 35,
      "endOffsetInclusive": 38,
      "value": " 123"
    },
    {
      "type": "STREET",
      "startOffset": 39,
      "endOffsetInclusive": 50,
      "value": " Main Street"
    },
    {
      "type": "CITY",
      "startOffset": 52,
      "endOffsetInclusive": 60,
      "value": " New York"
    }
  ],
  "total_entities": 3
}
```

## 🎯 Detected PII Types

| Type | Description | Example |
|------|-------------|---------|
| `BUILDINGNUM` | Building number | "123" |
| `STREET` | Street name | "Main Street" |
| `CITY` | City name | "New York" |
| `PERSON` | Person name | "John Smith" |
| `EMAIL` | Email address | "john@example.com" |
| `PHONE` | Phone number | "555-1234" |
| `SSN` | Social Security Number | "123-45-6789" |
| `CREDIT_CARD` | Credit card number | "1234-5678-9012-3456" |

## 📊 API Response Format

```json
{
  "has_pii": boolean,
  "detected_entities": [
    {
      "type": "string",
      "startOffset": number,
      "endOffsetInclusive": number,
      "value": "string"
    }
  ],
  "total_entities": number
}
```

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Kill existing processes
pkill -f uvicorn
pkill -f localtunnel
pkill -f cloudflared
```

### Model Loading Issues
- Ensure CUDA is available: `nvidia-smi`
- Check masking_env has torch and transformers installed
- Verify model downloads successfully

### Connection Issues
- Check if API server is running: `curl http://localhost:8000/health`
- Verify tunnel is active: Check terminal output for tunnel URL
- Test with different tunnel service if one fails

## 📁 Project Structure

```
PII-detector-Backend/
├── api.py                    # FastAPI application
├── pii_detection_service.py  # Piranha model integration
├── pii_detection_logic.py    # Simple regex-based detection
├── requirements.txt          # Python dependencies
├── pyproject.toml           # UV project configuration
└── README.md                # This file
```

## 🌐 Public Access URLs

### Current Working URLs:
- **LocalTunnel**: https://sixty-months-listen.loca.lt
- **Cloudflare**: https://interactive-achieved-onion-dsc.trycloudflare.com

### Access Points:
- **API**: `https://your-url.com/`
- **Swagger UI**: `https://your-url.com/docs`
- **Health**: `https://your-url.com/health`
- **PII Detection**: `https://your-url.com/detect-pii`

## 🚀 Quick Start Commands

```bash
# 1. Start API
cd /home/ide/PII-detector-Backend
activate_mask
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000

# 2. Start Tunnel (in new terminal)
cd /home/ide/PII-detector-Backend
activate_mask
npx localtunnel --port 8000

# 3. Test API
curl https://your-tunnel-url.com/health
```

## 📝 Notes

- The API uses the Piranha model for advanced PII detection
- GPU acceleration is automatically used if CUDA is available
- API keys are required for all `/detect-pii` requests
- Tunnel URLs change each time you restart the tunnel service
- The model loads on startup and may take a few seconds

## 🆘 Support

If you encounter issues:
1. Check that masking_env is activated
2. Verify all dependencies are installed
3. Ensure port 8000 is not in use
4. Check tunnel service is running
5. Test with local URL first: `http://localhost:8000`
