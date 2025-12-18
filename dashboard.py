from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from Blockchain_package.blockchain import Blockchain
import mysql.connector

app = FastAPI()
templates = Jinja2Templates(directory="templates")

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        database="honeypot_logs",
        user="honeypot_user",
        password="kali",
    )

# Load blockchain
chain = Blockchain()   # this will call loadchain("blockchain.json") internally [file:2]

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/blocks")
def get_blocks(request: Request):
    blocks = []
    for b in chain.chain:
        blocks.append({
            "index": b.index,
            "timestamp": b.timestamp,
            "hash": b.hash,
            "previous_hash": b.previous_hash,
            "nonce": b.nonce,
            "transactions": b.transactions,  # list of dicts with loghash, signature, file [file:2][file:3]
        })
    return templates.TemplateResponse(
        "blocks.html",
        {"request": request, "blocks": blocks},
    )

@app.get("/attempts")
def get_attempts(request: Request):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT timestamp, ip, port, username, password FROM ssh_attempts ORDER BY timestamp DESC")
    attempts = cursor.fetchall()
    cursor.close()
    conn.close()
    return templates.TemplateResponse(
        "attempts.html",
        {"request": request, "attempts": attempts},
    )
