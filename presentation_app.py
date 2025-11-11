from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

@app.route('/')
def index():
    return render_template('presentation.html')

@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)

if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    print("🚀 Starting 3D Entrepreneurship Presentation Server...")
    print("📊 Open your browser at: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
