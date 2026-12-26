from flask import Flask, request, redirect
import requests
import datetime
import os

app = Flask(__name__)

LOG_FILE = "hits.log"

@app.route("/trap/<token>")
def trap(token):
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    if ip and "," in ip:
        ip = ip.split(",")[0].strip()

    ua = request.headers.get("User-Agent", "unknown")
    now = datetime.datetime.now().isoformat()

    geo = {}
    try:
        r = requests.get(
            f"http://ip-api.com/json/{ip}",
            params={"fields": "status,country,regionName,city,isp,query"},
            timeout=3
        )
        geo = r.json()
    except Exception as e:
        geo = {"error": str(e)}

    line = (
        f"{now} | token={token} | ip={ip} | ua={ua} | "
        f"city={geo.get('city')} | region={geo.get('regionName')} | "
        f"country={geo.get('country')} | isp={geo.get('isp')}\n"
    )

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)

    print(line, flush=True)
    return redirect("https://t.me/")

@app.route("/logs")
def logs():
    # чтобы можно было посмотреть лог через браузер
    if not os.path.exists(LOG_FILE):
        return "no hits yet"
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return "<pre>" + f.read() + "</pre>"

@app.route("/")
def index():
    return "ok"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)