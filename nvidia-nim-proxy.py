#!/usr/bin/env python3
"""
OpenAI-compatible API proxy for NVIDIA NIM
Allows using NVIDIA NIM models with services expecting OpenAI API format
"""

from flask import Flask, request, jsonify, Response
import requests
import json
import os
from datetime import datetime

app = Flask(__name__)

# Configuration - Set these via environment variables or modify directly
NVIDIA_API_KEY = os.getenv('NVIDIA_API_KEY', 'your-nvidia-api-key-here')
NVIDIA_BASE_URL = os.getenv('NVIDIA_BASE_URL', 'https://integrate.api.nvidia.com/v1')
DEFAULT_MODEL = os.getenv('DEFAULT_MODEL', 'meta/llama-3.1-405b-instruct')

# Model mapping (optional - maps OpenAI model names to NVIDIA models)
MODEL_MAPPING = {
    'gpt-3.5-turbo': 'meta/llama-3.1-8b-instruct',
    'gpt-4': 'meta/llama-3.1-70b-instruct',
    'gpt-4-turbo': 'meta/llama-3.1-405b-instruct',
}

def get_nvidia_model(openai_model):
    """Convert OpenAI model name to NVIDIA NIM model"""
    return MODEL_MAPPING.get(openai_model, openai_model)

def convert_messages(messages):
    """Convert OpenAI message format to NVIDIA NIM format if needed"""
    # NVIDIA NIM uses the same format as OpenAI, so just pass through
    return messages

@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    """Handle OpenAI-compatible chat completion requests"""
    try:
        data = request.json
        
        # Extract parameters
        model = get_nvidia_model(data.get('model', DEFAULT_MODEL))
        messages = convert_messages(data.get('messages', []))
        temperature = data.get('temperature', 0.7)
        max_tokens = data.get('max_tokens', 1024)
        stream = data.get('stream', False)
        top_p = data.get('top_p', 1.0)
        
        # Build NVIDIA NIM request
        nvidia_request = {
            'model': model,
            'messages': messages,
            'temperature': temperature,
            'max_tokens': max_tokens,
            'top_p': top_p,
            'stream': stream
        }
        
        # Forward request to NVIDIA NIM
        headers = {
            'Authorization': f'Bearer {NVIDIA_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        nvidia_url = f'{NVIDIA_BASE_URL}/chat/completions'
        
        if stream:
            # Handle streaming responses
            nvidia_response = requests.post(
                nvidia_url,
                headers=headers,
                json=nvidia_request,
                stream=True
            )
            
            def generate():
                for chunk in nvidia_response.iter_lines():
                    if chunk:
                        yield chunk + b'\n'
            
            return Response(generate(), mimetype='text/event-stream')
        else:
            # Handle non-streaming responses
            nvidia_response = requests.post(
                nvidia_url,
                headers=headers,
                json=nvidia_request
            )
            
            if nvidia_response.status_code == 200:
                # Return NVIDIA response (already in OpenAI format)
                return jsonify(nvidia_response.json())
            else:
                # Forward error from NVIDIA
                return jsonify({
                    'error': {
                        'message': nvidia_response.text,
                        'type': 'nvidia_api_error',
                        'code': nvidia_response.status_code
                    }
                }), nvidia_response.status_code
                
    except Exception as e:
        return jsonify({
            'error': {
                'message': str(e),
                'type': 'proxy_error',
                'code': 500
            }
        }), 500

@app.route('/v1/models', methods=['GET'])
def list_models():
    """List available models"""
    try:
        # Forward to NVIDIA NIM models endpoint
        headers = {
            'Authorization': f'Bearer {NVIDIA_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        nvidia_url = f'{NVIDIA_BASE_URL}/models'
        nvidia_response = requests.get(nvidia_url, headers=headers)
        
        if nvidia_response.status_code == 200:
            return jsonify(nvidia_response.json())
        else:
            # Return a basic list if NVIDIA endpoint fails
            return jsonify({
                'object': 'list',
                'data': [
                    {
                        'id': model,
                        'object': 'model',
                        'created': int(datetime.now().timestamp()),
                        'owned_by': 'nvidia'
                    }
                    for model in MODEL_MAPPING.values()
                ]
            })
    except Exception as e:
        # Return basic model list on error
        return jsonify({
            'object': 'list',
            'data': [
                {
                    'id': DEFAULT_MODEL,
                    'object': 'model',
                    'created': int(datetime.now().timestamp()),
                    'owned_by': 'nvidia'
                }
            ]
        })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'service': 'nvidia-nim-proxy'})

@app.route('/', methods=['GET'])
def index():
    """Root endpoint with usage info"""
    return jsonify({
        'service': 'NVIDIA NIM OpenAI-compatible Proxy',
        'endpoints': {
            'chat': '/v1/chat/completions',
            'models': '/v1/models',
            'health': '/health'
        },
        'usage': {
            'base_url': request.url_root.rstrip('/'),
            'example': 'Set this URL as your OpenAI API base URL in Janitor AI'
        }
    })

if __name__ == '__main__':
    # Print startup info
    print("=" * 60)
    print("NVIDIA NIM OpenAI-compatible Proxy Server")
    print("=" * 60)
    print(f"NVIDIA Base URL: {NVIDIA_BASE_URL}")
    print(f"Default Model: {DEFAULT_MODEL}")
    print(f"API Key configured: {'Yes' if NVIDIA_API_KEY != 'your-nvidia-api-key-here' else 'No - Please set NVIDIA_API_KEY!'}")
    print("=" * 60)
    print("\nStarting server on http://0.0.0.0:5000")
    print("\nFor Janitor AI, use this as your API URL:")
    print("  http://YOUR_SERVER_IP:5000/v1")
    print("\nPress Ctrl+C to stop")
    print("=" * 60)
    
    # Run server
    app.run(host='0.0.0.0', port=5000, debug=False)
