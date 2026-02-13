# -*- coding: utf-8 -*-
import requests
import json
import sys
import io

# Fix Windows encoding issue
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Change to your server address
BASE_URL = "http://localhost:8000"


def test_list_models():
    """Test get models list"""
    print("\n=== Testing Get Models List ===")
    response = requests.get(f"{BASE_URL}/api/tags")
    result = response.json()
    print(json.dumps(result, indent=2, ensure_ascii=False))

    if "models" in result:
        print(f"\nFound {len(result['models'])} model(s)")
        for model in result['models']:
            print(f"  - {model['name']}")
    return result


def test_generate(model_name):
    """Test generate endpoint"""
    print("\n=== Testing Generate Endpoint ===")
    data = {
        "model": model_name,
        "prompt": "Hello, introduce yourself in one sentence",
        "stream": False
    }
    response = requests.post(f"{BASE_URL}/api/generate", json=data)
    result = response.json()

    if "response" in result:
        print(f"Model: {result.get('model')}")
        print(f"Response: {result['response']}")
    return result


def test_chat(model_name):
    """Test chat endpoint"""
    print("\n=== Testing Chat Endpoint ===")
    data = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": "Say hello and introduce yourself briefly"}
        ],
        "stream": False
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=data)
    result = response.json()

    if "message" in result:
        print(f"Model: {result.get('model')}")
        print(f"Response: {result['message'].get('content')}")
    return result


if __name__ == "__main__":
    try:
        # Test if API is accessible
        print("=== Testing API Connection ===")
        response = requests.get(BASE_URL)
        print("API service is running!")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))

        # Get available models
        models_result = test_list_models()

        # Test with the first available model
        if "models" in models_result and len(models_result["models"]) > 0:
            model_name = models_result["models"][0]["name"]
            print(f"\n\nUsing model: {model_name}")

            # Uncomment to test generate
            # test_generate(model_name)

            # Test chat
            test_chat(model_name)
        else:
            print("\nNo models found! Please install a model first:")
            print("  ollama pull llama2")

    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to API service")
        print("Please make sure FastAPI service is running on", BASE_URL)
    except Exception as e:
        print(f"Error: {str(e)}")
