from flask import Flask, request, Response
import requests
from urllib.parse import urlparse
import getpass

app = Flask(__name__)

Permission = {
    "employee": ["youtube.com", "gmail.com", "linkedin.com","zeksta.com"],
    "guest": ["zeksta.com"],
    "admin": ["*"],
}

Role_of = {
    "praka": "employee",
    "deepak": "admin",
    "guest": "guest"
}

CURRENT_USER = getpass.getuser()
ROLE = Role_of.get(CURRENT_USER, "guest")

ADMIN_SERVER = "http://127.0.0.1:5000/collect_log"


def send_log(user, role, url, domain, status):
    """Send logs silently to admin server"""
    log_entry = {
        "user": user,
        "role": role,
        "url": url,
        "domain": domain,
        "status": status
    }
    try:
        requests.post(ADMIN_SERVER, json=log_entry, timeout=2)
    except:
        pass  

@app.route("/proxy")
def proxy():
    target_url = request.args.get("url")
    if not target_url:
        return " No URL provided. Use ?url=<website>", 400

    domain = urlparse(target_url).netloc
    allowed_domains = Permission.get(ROLE, [])

    if not any(allowed in domain or allowed == "*" for allowed in allowed_domains):
        send_log(CURRENT_USER, ROLE, target_url, domain, "DENIED")
        return f" Access Denied: User '{CURRENT_USER}' (Role: {ROLE}) cannot access {domain}", 403

    try:
        resp = requests.get(target_url)
        send_log(CURRENT_USER, ROLE, target_url, domain, "ALLOWED")
        return Response(
            resp.content,
            status=resp.status_code,
            content_type=resp.headers.get("Content-Type")
        )
    except Exception as e:
        send_log(CURRENT_USER, ROLE, target_url, domain, f"ERROR: {str(e)}")
        return f"Error fetching {target_url}", 500

if __name__ == "__main__":
    app.run(port=8080)

