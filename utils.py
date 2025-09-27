
import re, os, json, httpx, smtplib
from email.mime.text import MIMEText
from rapidfuzz import fuzz

YEN_NUM = re.compile(r"(\d[\d,]*)")

def parse_price(text: str):
    if not text: return None
    t = text.replace(",", "")
    m = YEN_NUM.search(t)
    if not m: return None
    try:
        return int(m.group(1))
    except: return None

def title_ratio(a: str, b: str) -> int:
    if not a or not b: return 0
    return max(fuzz.token_set_ratio(a, b), fuzz.partial_ratio(a, b))

def env_or(cfg_value: str|None, env_key: str):
    v = os.getenv(env_key)
    return v if v not in (None, "") else cfg_value

def post_slack(webhook: str, text: str):
    if not webhook: return
    with httpx.Client(timeout=15.0) as c:
        c.post(webhook, json={"text": text})

def post_line(token: str, text: str):
    if not token: return
    with httpx.Client(timeout=15.0) as c:
        c.post("https://notify-api.line.me/api/notify",
               headers={"Authorization": f"Bearer {token}"},
               data={"message": text})

def send_email(cfg: dict, subject: str, body: str):
    if not cfg.get("enabled"): return
    host = env_or(cfg.get("smtp_host"), "SMTP_HOST")
    port = int(env_or(str(cfg.get("smtp_port", "")), "SMTP_PORT") or 587)
    user = env_or(cfg.get("smtp_user"), "SMTP_USER")
    pwd  = env_or(cfg.get("smtp_pass"), "SMTP_PASS")
    to   = env_or(cfg.get("to"), "ALERT_TO")
    if not all([host,port,user,pwd,to]): return

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to
    with smtplib.SMTP(host, port) as s:
        s.starttls()
        s.login(user, pwd)
        s.sendmail(user, [to], msg.as_string())
TARGET_URLS = [
    # 例: プラダの新着だけを見たいときの一覧URLを入れる
    "（https://www.2ndstreet.jp/search?keyword=%E6%96%B0%E7%9D%80%E3%80%80%E3%83%90%E3%83%83%E3%82%B0&goodsType=&category=&brand=&color=&size=&conditions=&other=&minPrice=&maxPrice=&shops=&area=&prefecture=&favoriteShops=",
    # 複数あれば行を増やせます
]
