import hashlib
import json
import time


class Block:
    def __init__(self, index, transactions, previous_hash, nonce=0):
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.compute_hash()

    def compute_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)

        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self, difficulty=4):
        self.difficulty = difficulty
        self.chain = []
        self.pending_transactions = []
        self.load_chain()

        if not self.chain:
            self.chain.append(self.create_genesis_block())

    def create_genesis_block(self):
        return Block(0, ["GENESIS BLOCK"], "0")

    def add_transaction(self, data):
        """Data is a dict containing {hash, signature, logfile_name}"""
        self.pending_transactions.append(data)

    def mine_pending_transactions(self):
        if not self.pending_transactions:
            return None

        last_hash = self.chain[-1].hash
        new_block = Block(len(self.chain), self.pending_transactions, last_hash)

        target = "0" * self.difficulty
        while not new_block.hash.startswith(target):
            new_block.nonce += 1
            new_block.hash = new_block.compute_hash()

        self.chain.append(new_block)
        self.pending_transactions = []
        self.save_chain()

        return new_block

    def save_chain(self, filename="blockchain.json"):
        chain_data = []
        for block in self.chain:
            chain_data.append({
                "index": block.index,
                "timestamp": block.timestamp,
                "transactions": block.transactions,
                "previous_hash": block.previous_hash,
                "nonce": block.nonce,
                "hash": block.hash
            })

        with open(filename, "w") as f:
            json.dump(chain_data, f, indent=4)

    def load_chain(self, filename="blockchain.json"):
        try:
            with open(filename, "r") as f:
                chain_data = json.load(f)

            for b in chain_data:
                block = Block(
                    b["index"],
                    b["transactions"],
                    b["previous_hash"],
                    b["nonce"],
                )
                block.timestamp = b["timestamp"]
                block.hash = b["hash"]
                self.chain.append(block)

        except FileNotFoundError:
            pass
