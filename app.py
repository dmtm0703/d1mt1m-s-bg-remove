from flask import Flask, request, send_file
from flask_cors import CORS
import io
import os
from PIL import Image

app = Flask(__name__)
CORS(app)

# ЭТОТ БЛОК УБЕРЕТ ОШИБКУ 404 ПРИ ПЕРЕХОДЕ ПО ССЫЛКЕ
@app.route('/', methods=['GET'])
def index():
    return "Backend is Live! Use /remove-bg endpoint for processing.", 200

@app.route('/remove-bg', methods=['POST'])
def process_image():
    # Импортируем rembg только здесь, чтобы сервер стартовал за секунды
    from rembg import remove 
    
    if 'file' not in request.files:
        return {"error": "No file found"}, 400
    
    file = request.files['file']
    try:
        input_image = Image.open(file.stream)
        # ВНИМАНИЕ: Первый раз будет качаться модель (1-2 минуты)
        output_image = remove(input_image)
        
        img_io = io.BytesIO()
        output_image.save(img_io, 'PNG')
        img_io.seek(0)
        return send_file(img_io, mimetype='image/png')
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)