# NVIDIA NIM OpenAI-Compatible Proxy

A simple Flask-based proxy server that makes NVIDIA NIM APIs compatible with OpenAI's API format, allowing you to use NVIDIA NIM models with Janitor AI and other services that expect OpenAI-compatible endpoints.

## Features

- ✅ OpenAI-compatible `/v1/chat/completions` endpoint
- ✅ Streaming and non-streaming responses
- ✅ Model listing endpoint
- ✅ Automatic model name mapping (optional)
- ✅ Simple configuration via environment variables

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Your NVIDIA API Key

Get your API key from [NVIDIA NIM](https://build.nvidia.com/):

```bash
export NVIDIA_API_KEY="nvapi-your-api-key-here"
```

### 3. Run the Proxy Server

```bash
python nvidia-nim-proxy.py
```

The server will start on `http://0.0.0.0:5000`

## Configuration

Set these environment variables before running:

```bash
# Required
export NVIDIA_API_KEY="your-nvidia-api-key"

# Optional
export NVIDIA_BASE_URL="https://integrate.api.nvidia.com/v1"  # Default NVIDIA NIM URL
export DEFAULT_MODEL="meta/llama-3.1-405b-instruct"            # Default model to use
```

## Using with Janitor AI (Android)

1. **Start the proxy server** on a machine accessible from your Android device (same WiFi network or public server)

2. **Find your server's IP address:**
   - On Linux/Mac: `hostname -I` or `ifconfig`
   - On Windows: `ipconfig`
   - Or use a service like ngrok for public access

3. **Configure Janitor AI:**
   - Open Janitor AI settings
   - Select "OpenAI" as the API provider
   - Set API URL to: `http://YOUR_SERVER_IP:5000/v1`
   - Set API Key to: `dummy` (or any value - not used by proxy)
   - The proxy will use your NVIDIA_API_KEY automatically

## Using with Public Access (ngrok)

If you want to access the proxy from anywhere:

```bash
# Install ngrok
# Then run:
ngrok http 5000
```

Use the ngrok HTTPS URL in Janitor AI:
```
https://xxxx-xx-xx-xxx-xxx.ngrok.io/v1
```

## Available Endpoints

- `POST /v1/chat/completions` - Chat completions (OpenAI-compatible)
- `GET /v1/models` - List available models
- `GET /health` - Health check
- `GET /` - Service info

## Model Mapping

The proxy includes automatic model name translation:

| OpenAI Model | NVIDIA NIM Model |
|--------------|------------------|
| gpt-3.5-turbo | meta/llama-3.1-8b-instruct |
| gpt-4 | meta/llama-3.1-70b-instruct |
| gpt-4-turbo | meta/llama-3.1-405b-instruct |

You can also use NVIDIA model names directly.

## Example Request

```bash
curl http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer dummy" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Hello!"}],
    "temperature": 0.7,
    "max_tokens": 100
  }'
```

## Supported Parameters

- `model` - Model name (maps to NVIDIA models)
- `messages` - Chat messages array
- `temperature` - Sampling temperature (0-2)
- `max_tokens` - Maximum tokens to generate
- `top_p` - Nucleus sampling parameter
- `stream` - Enable streaming responses (true/false)

## Troubleshooting

**"Connection refused" error:**
- Make sure the server is running
- Check firewall settings
- Verify the IP address is correct

**"Unauthorized" error:**
- Check your NVIDIA_API_KEY is set correctly
- Verify your API key is valid at build.nvidia.com

**Model not found:**
- Check available models at https://build.nvidia.com/
- Update MODEL_MAPPING in the code if needed

## Security Notes

⚠️ This proxy does NOT validate incoming requests - it trusts that only you will use it.

For production use, consider adding:
- API key authentication
- Rate limiting
- HTTPS (use nginx/caddy as reverse proxy)
- Firewall rules

## License

MIT License - Free to use and modify
