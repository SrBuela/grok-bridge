import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

GROK_API_URL = "https://api.x.ai/v1/chat/completions"
GROK_API_KEY = os.environ.get("GROK_API_KEY")

@app.route('/grok-bridge', methods=['POST'])
def grok_bridge():
    if not GROK_API_KEY:
        return jsonify({"error": "GROK_API_KEY not set on server"}), 500

    data = request.get_json()
    user_message = data.get('message', '')

    headers = {
        "Authorization": f"Bearer {GROK_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "grok-beta",
        "messages": [{"role": "user", "content": user_message}]
    }

    try:
        response = requests.post(GROK_API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        grok_reply = response.json()['choices'][0]['message']['content']
        return jsonify({"reply": grok_reply})
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Grok API request failed: {str(e)}"}), 500
    except (KeyError, IndexError) as e:
        return jsonify({"error": f"Unexpected response from Grok: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))