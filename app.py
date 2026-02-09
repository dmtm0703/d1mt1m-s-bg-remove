from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import io
import os
from PIL import Image
from rembg import remove, new_session

app = Flask(__name__)
# Настраиваем CORS максимально открыто
CORS(app, resources={r"/*": {"origins": "*"}})

# Создаем сессию с легкой моделью u2netp (специально для слабых серверов)
session = new_session("u2netp")

@app.route('/', methods=['GET'])
def index():
    return "Backend is running!", 200

@app.route('/remove-bg', methods=['POST'])
def process_image():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    
    try:
        input_image = Image.open(file.stream)
        
        # Используем легкую модель, чтобы сервер не упал
        output_image = remove(input_image, session=session)
        
        img_io = io.BytesIO()
        output_image.save(img_io, 'PNG')
        img_io.seek(0)
        
        return send_file(img_io, mimetype='image/png')
    except Exception as e:
        # Если всё-таки упадет, мы увидим причину в логах
        print(f"Error processing image: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)