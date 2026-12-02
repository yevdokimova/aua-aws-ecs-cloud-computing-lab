from flask import Flask
import socket
import os

app = Flask(__name__)

@app.route("/")
def home():
    return f"""
    <h1>AUA Cloud Computing Lab</h1>
    <h2>Hello from Amazon ECS!</h2>
    <p>Container hostname: {socket.gethostname()}</p>
    """

app.run(host="0.0.0.0", port=8080)