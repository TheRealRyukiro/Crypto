"""
CIPHER CRYPTOCURRENCY
A simple proof-of-work blockchain implementation in Python.

Currency: Cipher
Unit: Salt (1 Cipher = 1,000,000 Salts, similar to Bitcoin's satoshis)
"""

import hashlib
import time
import json


class Block:
    """
    Represents a single block in the Cipher blockchain.

    A block contains:
    - index: position in the chain
    - timestamp: when the block was created
    - data: the payload (later this will be transactions)
    - previous_hash: hash of the parent block (creates the chain link)
    - nonce: a number we increment during mining
    - hash: the block's unique identifier (SHA-256 digest)
    """

    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """
        Calculates the SHA-256 hash of the block's contents.

        We concatenate all block data into a single string, then hash it.
        Changing ANY field (even by one bit) completely changes the hash.
        """
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)

        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty):
        """
        Performs proof-of-work to find a valid hash.

        We increment the nonce until the hash starts with 'difficulty' number of zeros.
        Example: If difficulty=4, we need a hash like "0000abc123..."

        This is computationally expensive by design. Higher difficulty = more security.
        """
        target = "0" * difficulty  # Create target string like "0000"

        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()

        print(f"Block mined: {self.hash}")


class Blockchain:
    """
    Manages the chain of blocks and enforces consensus rules for Cipher.
    """

    def __init__(self, difficulty=4):
        """
        Initializes the Cipher blockchain with a genesis block.

        difficulty: Number of leading zeros required in a valid hash.
                   Bitcoin adjusts this every 2016 blocks. We'll keep it fixed for now.
        """
        self.chain = [self.create_genesis_block()]
        self.difficulty = difficulty

    def create_genesis_block(self):
        """
        Creates the first block in the chain (block 0).

        The genesis block has no previous_hash (we use "0").
        In Bitcoin, the genesis block contains a timestamp and message from Satoshi.
        For Cipher, we include our own message.
        """
        return Block(0, time.time(), "Cipher Genesis Block - In Cryptography We Trust", "0")

    def get_latest_block(self):
        """Returns the most recent block in the chain."""
        return self.chain[-1]

    def add_block(self, data):
        """
        Adds a new block to the chain.

        Steps:
        1. Get the previous block's hash
        2. Create a new block with incremented index
        3. Mine the block (proof-of-work)
        4. Append to the chain
        """
        previous_block = self.get_latest_block()
        new_block = Block(
            index=previous_block.index + 1,
            timestamp=time.time(),
            data=data,
            previous_hash=previous_block.hash
        )

        print(f"Mining block {new_block.index}...")
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        print(f"Block {new_block.index} added to the chain!\n")

        return new_block

    def is_chain_valid(self):
        """
        Validates the integrity of the blockchain.

        Checks:
        1. Each block's hash is correctly calculated
        2. Each block's previous_hash matches the actual previous block
        3. Each block satisfies the proof-of-work difficulty

        If any check fails, the chain has been tampered with.
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Check if current block's hash is valid
            if current_block.hash != current_block.calculate_hash():
                print(f"Block {i} has been tampered with!")
                return False

            # Check if the chain link is intact
            if current_block.previous_hash != previous_block.hash:
                print(f"Block {i}'s previous_hash doesn't match block {i-1}!")
                return False

            # Check if proof-of-work was done
            if not current_block.hash.startswith("0" * self.difficulty):
                print(f"Block {i} doesn't satisfy proof-of-work!")
                return False

        return True

    def print_chain(self):
        """Pretty-prints the entire blockchain."""
        print(f"{'='*70}")
        print(f"CIPHER BLOCKCHAIN - Total Blocks: {len(self.chain)}")
        print(f"{'='*70}\n")

        for block in self.chain:
            print(f"--- Block {block.index} ---")
            print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(block.timestamp))}")
            print(f"Data: {block.data}")
            print(f"Previous Hash: {block.previous_hash}")
            print(f"Hash: {block.hash}")
            print(f"Nonce: {block.nonce}")
            print()

    def get_chain_height(self):
        """Returns the number of blocks in the chain."""
        return len(self.chain)


# ============================================================================
# TEST THE BLOCKCHAIN
# ============================================================================

if __name__ == "__main__":
    print("=== CIPHER CRYPTOCURRENCY - Blockchain Test ===\n")

    # Create a blockchain with difficulty 4 (requires 4 leading zeros)
    cipher_chain = Blockchain(difficulty=4)

    # Add some blocks
    cipher_chain.add_block("First block data")
    cipher_chain.add_block("Second block data")
    cipher_chain.add_block("Third block data")

    # Print the entire chain
    print("\n=== Blockchain Contents ===\n")
    cipher_chain.print_chain()

    # Validate the chain
    print("=== Validating Blockchain ===")
    is_valid = cipher_chain.is_chain_valid()
    print(f"Is blockchain valid? {is_valid}\n")

    # Demonstrate tampering
    print("=== Attempting to Tamper with Block 1 ===")
    cipher_chain.chain[1].data = "HACKED DATA"
    print("Changed block 1's data to 'HACKED DATA'")
    print(f"Is blockchain still valid? {cipher_chain.is_chain_valid()}\n")
