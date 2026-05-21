from flask import Flask, send_from_directory

app = Flask(__name__)

@app.route("/")
def home():
    return send_from_directory("build/web", "index.html")

@app.route("/<path:path>")
def static_proxy(path):
    return send_from_directory("build/web", path)

if __name__ == "__main__":
    app.run(debug=True)