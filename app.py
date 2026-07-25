import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai

app = Flask(__name__)
# Wajib agar React bisa ngobrol dengan Python
CORS(app) 

API_KEY = os.environ.get("GEMINI_API_KEY", "")
if API_KEY:
    genai.configure(api_key=API_KEY)

model = genai.GenerativeModel('gemini-1.5-flash')

@app.route('/health')
def health():
    return jsonify({"status": "ok", "message": "Void API is running"})

@app.route('/api/analyze', methods=['POST'])
def analyze():
    if not API_KEY:
        return jsonify({"error": "Sistem belum terhubung ke Gemini API."}), 500

    data = request.json
    user_input = data.get('text', '')

    if not user_input.strip():
        return jsonify({"error": "Ruang masih kosong. Tuliskan pikiranmu."}), 400

    prompt = f"""
    Lakukan cognitive decluttering pada teks ini: "{user_input}"
    
    KEMBALIKAN HANYA JSON DENGAN STRUKTUR INI:
    {{
      "ringkasan": "Inti masalah (maksimal 10 kata)",
      "kategori": "Kategori spesifik (Maksimal 3 kata)",
      "fakta_vs_emosi": "Pisahkan fakta dan asumsi (maksimal 2 kalimat)",
      "aksi_mikro": "Langkah pertama yang sangat mudah (maksimal 10 kata)",
      "aksi_detail": [
        {{
          "title": "Judul Langkah 1",
          "description": "Penjelasan singkat",
          "substeps": ["Detail aksi 1", "Detail aksi 2"]
        }},
        {{
          "title": "Judul Langkah 2",
          "description": "Penjelasan singkat",
          "substeps": ["Detail aksi 1", "Detail aksi 2"]
        }}
      ],
      "vibe_color": "Hex color gelap/neon (#...) merepresentasikan solusi"
    }}
    """

    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json"
            )
        )
        
        result_json = json.loads(response.text)
        
        # Perhatikan: React meminta struktur { "success": true, "data": {...} }
        return jsonify({
            "success": True,
            "data": result_json
        })

    except Exception as e:
        print(f"Error Detail: {str(e)}")
        return jsonify({"error": "Sistem kelebihan beban emosi. Coba kalimat lain."}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(debug=False, host='0.0.0.0', port=port)