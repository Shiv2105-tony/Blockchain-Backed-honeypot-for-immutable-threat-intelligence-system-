from fastapi import FastAPI
from Blockchain_package.blockchain import Blockchain

app = FastAPI()
chain = Blockchain()


@app.get("/chain")
def get_chain():
    return [
        {
            "index": b.index,
            "timestamp": b.timestamp,
            "transactions": b.transactions,
            "previous_hash": b.previous_hash,
            "nonce": b.nonce,
            "hash": b.hash,
        }
        for b in chain.chain
    ]


@app.post("/add")
def add_data(data: dict):
    chain.add_transaction(data)
    block = chain.mine_pending_transactions()
    return {"status": "added", "block": block.index}


@app.get("/latest")
def get_latest():
    b = chain.chain[-1]
    return {
        "index": b.index,
        "hash": b.hash,
        "transactions": b.transactions
    }
