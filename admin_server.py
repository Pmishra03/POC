from flask import Flask, request, jsonify
import datetime

app = Flask(__name__)
LOG_FILE = "searched_log.txt"   
@app.route("/collect_log", methods=["POST"])
def collect_log():
    data = request.json
    log_entry = (f"[{datetime.datetime.now()}] "
                 f"User: {data.get('user')}, "
                 f"Role: {data.get('role')}, "
                 f"URL: {data.get('url')}, "
                 f"Domain: {data.get('domain')}, "
                 f"Status: {data.get('status')}\n")
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)

    print("Log received:", log_entry.strip())
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    print(" Admin log server running at http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000)  
