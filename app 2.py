That's a crucial and realistic addition\! In a real-world supply chain, a "receipt" is essentially a verifiable record of asset transfer or change of ownership.

I'll update the Python code to include a separate **Transaction** class, which allows for the concept of multiple **transactions (receipts)** to be bundled into a single **Block** before the block is mined (added to the chain).

### Updated Python Code: Supply Chain Tracker with Receipts

This updated code introduces a `Transaction` class and modifies the `SupplyChainBlockchain` to manage a list of pending transactions, which are then added to a block.

```python
import hashlib
import json
import time
from typing import Dict, Any, List

# --- 1. Transaction Class: Represents a single "Receipt" or event ---
class Transaction:
    """Represents a single event or receipt in the supply chain."""
    def __init__(self, product_id: str, role: str, action: str, details: Dict[str, Any]):
        self.product_id = product_id
        self.role = role
        self.action = action
        self.details = details
        self.timestamp = time.time()
        
    def to_dict(self) -> Dict[str, Any]:
        """Returns the transaction data as a dictionary for hashing/storage."""
        return {
            'product_id': self.product_id,
            'role': self.role,
            'action': self.action,
            'details': self.details,
            'timestamp': self.timestamp
        }

# --- 2. Block Class: Bundles multiple Transactions (Receipts) ---
class Block:
    """
    A single link in the chain, now bundling a list of transactions.
    """
    def __init__(self, index: int, timestamp: float, transactions: List[Dict[str, Any]], previous_hash: str = '0'):
        self.index = index
        self.timestamp = timestamp
        self.transactions = transactions # List of transaction dictionaries
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()
        
    def calculate_hash(self) -> str:
        """Creates a SHA-256 hash for the block's contents, including all receipts."""
        # Use json.dumps to get a consistent string representation of the block data
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()
        
    def __repr__(self):
        # A clean way to print the block for traceability
        return f"Block(ID:{self.index}, Hash:{self.hash[:8]}, Prev_Hash:{self.previous_hash[:8]}, Transactions:{len(self.transactions)})"

# --- 3. Blockchain Class: Manages the ledger and transaction pool ---
class SupplyChainBlockchain:
    """The main ledger that holds all blocks, transactions, and manages chain operations."""
    def __init__(self):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = [] # Pool for new receipts/transactions
        self.create_genesis_block()

    def create_genesis_block(self):
        """The first block in the chain."""
        self.chain.append(
            Block(
                index=0,
                timestamp=time.time(),
                transactions=[Transaction("GENESIS", "System", "Initialized", {"note": "Chain started"}).to_dict()],
                previous_hash="0"
            )
        )

    def get_latest_block(self) -> Block:
        """Returns the most recently added block."""
        return self.chain[-1]

    def new_transaction(self, product_id: str, role: str, action: str, details: Dict[str, Any]) -> int:
        """Adds a new receipt/transaction to the pool of pending transactions."""
        new_receipt = Transaction(product_id, role, action, details)
        self.pending_transactions.append(new_receipt)
        print(f"💰 New Receipt/Transaction Added: {action} by {role}")
        return self.get_latest_block().index + 1

    def mine_pending_transactions(self) -> Block:
        """
        Mines a new block, adding all pending transactions (receipts) to it.
        This simulates the creation of a Block at the end of a logistical stage.
        """
        if not self.pending_transactions:
            print("No pending receipts to mine!")
            return self.get_latest_block()

        latest_block = self.get_latest_block()
        new_index = latest_block.index + 1
        new_timestamp = time.time()
        new_previous_hash = latest_block.hash

        # Extract transaction data from the Transaction objects
        transactions_to_add = [tx.to_dict() for tx in self.pending_transactions]

        new_block = Block(
            index=new_index,
            timestamp=new_timestamp,
            transactions=transactions_to_add,
            previous_hash=new_previous_hash
        )

        self.chain.append(new_block)
        self.pending_transactions = [] # Clear the pool after mining
        
        print(f"✅ New Block Mined! Index: {new_block.index}, Receipts: {len(transactions_to_add)}")
        return new_block

    def is_chain_valid(self) -> bool:
        """Checks the chain integrity."""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Check 1: Hash integrity
            if current_block.hash != current_block.calculate_hash():
                print(f"Chain Invalid: Block {current_block.index} hash corrupted!")
                return False
            
            # Check 2: Link integrity
            if current_block.previous_hash != previous_block.hash:
                print(f"Chain Invalid: Block {current_block.index} link broken!")
                return False
                
        return True

    def track_product_journey(self, product_id: str) -> List[Dict[str, Any]]:
        """Searches all blocks for transactions related to a specific Product ID."""
        journey = []
        for block in self.chain:
            for receipt in block.transactions:
                if receipt.get("product_id") == product_id:
                    # Append the relevant transaction data
                    journey.append({
                        "Block_Index": block.index,
                        "Role": receipt.get("role"),
                        "Action": receipt.get("action"),
                        "Details": receipt.get("details"),
                        "Timestamp": time.ctime(receipt.get("timestamp"))
                    })
        return journey


# --- 4. Simulation Execution ---

if __name__ == "__main__":
    
    food_tracker = SupplyChainBlockchain()
    print("--- 1. INITIALIZING LEDGER AND GENESIS BLOCK ---")
    
    PRODUCT_ID_A = "MANGO-001" 
    
    # === STAGE 1: FARMER TO WHOLESALER ===
    
    # Farmer creates multiple receipts/transactions
    print("\n--- 2. FARMER STAGE: Creating Receipts/Transactions ---")
    food_tracker.new_transaction(PRODUCT_ID_A, "Farmer", "Harvested", {"location": "Farm X", "qty": 500, "date": "2025-09-25"})
    food_tracker.new_transaction(PRODUCT_ID_A, "Farmer", "Inspected", {"result": "Passed Quality Check", "inspector": "F-101"})
    food_tracker.new_transaction(PRODUCT_ID_A, "Farmer", "Packaged", {"packaging_type": "Crate 1", "shipper": "D-77"})
    
    # Mine the block (This concludes the Farmer's role and bundles all receipts)
    food_tracker.mine_pending_transactions() 
    
    # === STAGE 2: WHOLESALER TO DISTRIBUTOR ===

    # Wholesaler creates their receipts
    print("\n--- 3. WHOLESALER STAGE: Creating Receipts/Transactions ---")
    food_tracker.new_transaction(PRODUCT_ID_A, "Wholesaler", "Received", {"warehouse": "Hub Mumbai", "receiver": "W-202"})
    food_tracker.new_transaction(PRODUCT_ID_A, "Wholesaler", "Temp Logged", {"temp": "10°C", "humidity": "65%", "duration_hours": 48})
    
    # Distributor picks up and adds their receipt
    food_tracker.new_transaction(PRODUCT_ID_A, "Distributor", "Departure", {"truck_id": "T-42", "route": "North Highway"})
    
    # Mine the block (This concludes the transport/storage stage)
    food_tracker.mine_pending_transactions() 

    # === STAGE 3: CUSTOMER TRACEABILITY ===
    
    print("\n=======================================================")
    print(f"--- 4. CUSTOMER TRACING PRODUCT ID: {PRODUCT_ID_A} ---")
    print("=======================================================")
    
    journey = food_tracker.track_product_journey(PRODUCT_ID_A)
    
    if journey:
        for step in journey:
            # Displaying the receipt data clearly
            print(f"| **Block {step['Block_Index']}** | **{step['Role']}** -> {step['Action']}")
            # Formatting the details (receipt body)
            detail_str = ', '.join([f"{k}: {v}" for k, v in step['Details'].items()])
            print(f"|   *Receipt Details:* {detail_str}")
            print(f"|   *Time:* {step['Timestamp']}")
    else:
        print("Product not found on the blockchain.")
        
    # Final Integrity Check
    print("\n--- 5. FINAL CHAIN INTEGRITY CHECK ---")
    if food_tracker.is_chain_valid():
        print("✅ Blockchain is VALID. All receipts are secure.")
    else:
        print("❌ Blockchain is INVALID. Tampering detected!")
```