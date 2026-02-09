from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import io
import os
from PIL import Image

app = Flask(__name__)
CORS(app) # Это важно, чтобы браузер не блокировал запросы

# 1. Добавляем главную страницу, чтобы по ссылке не было 404
@app.route('/', methods=['GET'])
def index():
    return "Backend is running! Use /remove-bg endpoint for POST requests.", 200

# 2. Основной путь для удаления фона
@app.route('/remove-bg', methods=['POST'])
def process_image():
    # Импортируем rembg здесь, чтобы сервер запускался мгновенно
    from rembg import remove
    
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    try:
        input_image = Image.open(file.stream)
        # Убираем фон
        output_image = remove(input_image)
        
        img_io = io.BytesIO()
        output_image.save(img_io, 'PNG')
        img_io.seek(0)
        
        return send_file(img_io, mimetype='image/png')
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)