"""
CIPHER MINER
A standalone mining script for the Cipher cryptocurrency.

This script continuously mines new blocks and adds them to the blockchain.
In a real system, this would:
- Connect to a node to get pending transactions
- Mine blocks with transaction data + a coinbase reward
- Broadcast found blocks to the network

For now, we're mining blocks with placeholder data to understand the process.
"""

import time
import signal
import sys
from blockchain import Blockchain


class CipherMiner:
    """
    The mining component of Cipher.

    Responsibilities:
    - Find valid proof-of-work hashes for new blocks
    - Track mining statistics (hash rate, blocks found, etc.)
    - Eventually: collect transaction fees and block rewards
    """

    def __init__(self, difficulty=4):
        """
        Initialize the miner.

        difficulty: Mining difficulty (number of leading zeros required)
        """
        self.blockchain = Blockchain(difficulty=difficulty)
        self.is_mining = False
        self.blocks_mined = 0
        self.total_hashes = 0
        self.start_time = None

        # Setup graceful shutdown on Ctrl+C
        signal.signal(signal.SIGINT, self.stop_mining)

    def stop_mining(self, signum, frame):
        """
        Handle Ctrl+C gracefully.
        """
        print("\n\n=== Mining Stopped by User ===")
        self.is_mining = False
        self.print_statistics()
        sys.exit(0)

    def print_statistics(self):
        """
        Display mining statistics.
        """
        if self.start_time:
            elapsed_time = time.time() - self.start_time
            avg_time_per_block = elapsed_time / self.blocks_mined if self.blocks_mined > 0 else 0

            print("\n" + "="*70)
            print("MINING STATISTICS")
            print("="*70)
            print(f"Total Blocks Mined: {self.blocks_mined}")
            print(f"Total Hashes Computed: {self.total_hashes:,}")
            print(f"Total Mining Time: {elapsed_time:.2f} seconds")
            print(f"Average Time per Block: {avg_time_per_block:.2f} seconds")

            if elapsed_time > 0:
                hash_rate = self.total_hashes / elapsed_time
                print(f"Hash Rate: {hash_rate:.2f} hashes/second")

            print(f"Current Chain Height: {self.blockchain.get_chain_height()}")
            print("="*70 + "\n")

    def mine_single_block(self, data):
        """
        Mine a single block with the given data.

        This is similar to blockchain.add_block(), but we track statistics here.
        """
        previous_block = self.blockchain.get_latest_block()
        new_block_index = previous_block.index + 1

        print(f"\n{'='*70}")
        print(f"Mining Block #{new_block_index}")
        print(f"Difficulty: {self.blockchain.difficulty} (target: {'0' * self.blockchain.difficulty}...)")
        print(f"{'='*70}")

        block_start_time = time.time()

        # Create and mine the block
        from blockchain import Block
        new_block = Block(
            index=new_block_index,
            timestamp=time.time(),
            data=data,
            previous_hash=previous_block.hash
        )

        # Track hash attempts for this block
        block_hashes = 0

        # Mine the block (proof-of-work)
        target = "0" * self.blockchain.difficulty
        try:
            while new_block.hash[:self.blockchain.difficulty] != target:
                new_block.nonce += 1
                new_block.hash = new_block.calculate_hash()
                block_hashes += 1

                # Update global hash count in real-time (every 1000 hashes for performance)
                if block_hashes % 1000 == 0:
                    self.total_hashes += 1000

                # Print progress every 10000 hashes
                if block_hashes % 10000 == 0:
                    print(f"  Tried {block_hashes:,} hashes... (current: {new_block.hash[:16]}...)")

        except KeyboardInterrupt:
            # If interrupted, add remaining hashes to total
            remaining_hashes = block_hashes % 1000
            self.total_hashes += remaining_hashes
            print(f"\n  Mining interrupted after {block_hashes:,} attempts")
            raise  # Re-raise to be caught by the outer handler

        # Add any remaining hashes that weren't counted in the loop
        remaining_hashes = block_hashes % 1000
        self.total_hashes += remaining_hashes

        block_end_time = time.time()
        block_time = block_end_time - block_start_time

        # Add to blockchain
        self.blockchain.chain.append(new_block)

        # Update statistics
        self.blocks_mined += 1

        # Print success message
        print(f"\n✓ Block #{new_block_index} mined successfully!")
        print(f"  Hash: {new_block.hash}")
        print(f"  Nonce: {new_block.nonce:,}")
        print(f"  Attempts: {block_hashes:,} hashes")
        print(f"  Time: {block_time:.2f} seconds")
        print(f"  Hash Rate: {block_hashes/block_time:.2f} H/s")

        return new_block

    def start_continuous_mining(self, block_limit=None):
        """
        Start mining blocks continuously.

        block_limit: Optional limit on number of blocks to mine (None = infinite)
        """
        self.is_mining = True
        self.start_time = time.time()

        print("\n" + "="*70)
        print("CIPHER MINER STARTING")
        print("="*70)
        print(f"Difficulty: {self.blockchain.difficulty}")
        print(f"Genesis Block: {self.blockchain.chain[0].hash[:16]}...")

        if block_limit:
            print(f"Target: Mine {block_limit} blocks")
        else:
            print("Target: Continuous mining (Ctrl+C to stop)")

        print("="*70)

        block_count = 0

        try:
            while self.is_mining:
                # In a real system, this data would be:
                # - A bundle of pending transactions from the mempool
                # - A coinbase transaction paying the miner
                # For now, we use placeholder data
                block_data = f"Block data #{block_count + 1} - Timestamp: {time.time()}"

                self.mine_single_block(block_data)
                block_count += 1

                # Check if we've hit the limit
                if block_limit and block_count >= block_limit:
                    print(f"\n✓ Reached target of {block_limit} blocks!")
                    self.is_mining = False
                    break

                # Brief pause between blocks (optional, for readability)
                time.sleep(0.5)

        except KeyboardInterrupt:
            self.stop_mining(None, None)

        # Print final statistics
        self.print_statistics()

        # Validate the chain
        print("=== Validating Blockchain ===")
        is_valid = self.blockchain.is_chain_valid()
        print(f"Is blockchain valid? {is_valid}\n")


# ============================================================================
# MINER MODES
# ============================================================================

def interactive_mode():
    """
    Interactive mining mode - asks user for parameters.
    """
    print("\n" + "="*70)
    print("CIPHER MINER - Interactive Mode")
    print("="*70 + "\n")

    # Get difficulty
    while True:
        try:
            difficulty = int(input("Enter mining difficulty (2-6 recommended, default=4): ") or "4")
            if 1 <= difficulty <= 10:
                break
            else:
                print("Please enter a number between 1 and 10")
        except ValueError:
            print("Please enter a valid number")

    # Get block limit
    while True:
        try:
            limit_input = input("How many blocks to mine? (Enter number or 'continuous'): ").strip().lower()
            if limit_input == 'continuous' or limit_input == '':
                block_limit = None
                break
            else:
                block_limit = int(limit_input)
                if block_limit > 0:
                    break
                else:
                    print("Please enter a positive number")
        except ValueError:
            print("Please enter a valid number or 'continuous'")

    # Start mining
    miner = CipherMiner(difficulty=difficulty)
    miner.start_continuous_mining(block_limit=block_limit)


def quick_mine(num_blocks=3, difficulty=4):
    """
    Quick mining mode - mine N blocks with specified difficulty.
    """
    print("\n" + "="*70)
    print(f"CIPHER MINER - Quick Mode ({num_blocks} blocks, difficulty {difficulty})")
    print("="*70 + "\n")

    miner = CipherMiner(difficulty=difficulty)
    miner.start_continuous_mining(block_limit=num_blocks)

    # Print the blockchain
    print("\n=== Final Blockchain ===\n")
    miner.blockchain.print_chain()


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                      CIPHER CRYPTOCURRENCY                           ║
║                           MINER v1.0                                 ║
║                                                                      ║
║  Currency: Cipher | Unit: Salt | Consensus: Proof-of-Work          ║
╚══════════════════════════════════════════════════════════════════════╝
    """)

    # Check for command-line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "quick":
            # Quick mode: python miner.py quick [num_blocks] [difficulty]
            num_blocks = int(sys.argv[2]) if len(sys.argv) > 2 else 3
            difficulty = int(sys.argv[3]) if len(sys.argv) > 3 else 4
            quick_mine(num_blocks, difficulty)
        elif sys.argv[1] == "continuous":
            # Continuous mode: python miner.py continuous [difficulty]
            difficulty = int(sys.argv[2]) if len(sys.argv) > 2 else 4
            miner = CipherMiner(difficulty=difficulty)
            miner.start_continuous_mining(block_limit=None)
        else:
            print("Usage:")
            print("  python miner.py                    # Interactive mode")
            print("  python miner.py quick [blocks] [difficulty]")
            print("  python miner.py continuous [difficulty]")
    else:
        # No arguments - run interactive mode
        interactive_mode()
