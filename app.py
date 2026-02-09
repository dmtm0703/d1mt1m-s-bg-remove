from flask import Flask, request, send_file
from flask_cors import CORS
from rembg import remove
from PIL import Image
import io
import os  # Добавили для получения порта от Render

app = Flask(__name__)
# Разрешаем CORS для всех доменов, чтобы твой HTML мог достучаться до сервера
CORS(app)

@app.route('/remove-bg', methods=['POST'])
def process_image():
    if 'file' not in request.files:
        return {"error": "Файл не найден"}, 400
    
    file = request.files['file']
    if file.filename == '':
        return {"error": "Файл не выбран"}, 400

    try:
        input_image = Image.open(file.stream)
        # Удаление фона
        output_image = remove(input_image)
        
        img_io = io.BytesIO()
        output_image.save(img_io, 'PNG')
        img_io.seek(0)
        
        return send_file(img_io, mimetype='image/png')
    
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == '__main__':
    # ВАЖНО: Render сам назначает порт через переменную окружения PORT.
    # Если её нет (локально), используем 5000.
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)