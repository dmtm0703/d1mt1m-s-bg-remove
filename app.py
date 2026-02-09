from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import io
import os
from PIL import Image
from rembg import remove, new_session

app = Flask(__name__)
CORS(app)

# Используем самую крошечную модель (u2netp), она ест в 10 раз меньше памяти
session = new_session("u2netp")

@app.route('/', methods=['GET'])
def health():
    return "Ready", 200

@app.route('/remove-bg', methods=['POST'])
def process():
    if 'file' not in request.files:
        return jsonify({"error": "No file"}), 400
    
    file = request.files['file']
    
    try:
        # Открываем и уменьшаем изображение, если оно слишком большое
        img = Image.open(file.stream)
        if max(img.size) > 1500:
            img.thumbnail((1500, 1500))
        
        # Обработка
        output = remove(img, session=session)
        
        buf = io.BytesIO()
        output.save(buf, 'PNG')
        buf.seek(0)
        return send_file(buf, mimetype='image/png')
    except Exception as e:
        print(f"CRASH: {e}")
        return jsonify({"error": "Server overloaded"}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)