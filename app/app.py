from flask import Flask
import socket

app = Flask(__name__)

@app.route('/')
def index():
    return '<h1>ec2-docker-platform</h1><p>V2 - Running on Docker + EC2 + ASG</p>'

@app.route('/health')
def health():
    return {'status': 'ok'}

@app.route('/info')
def info():
    return {'hostname': socket.gethostname()}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)