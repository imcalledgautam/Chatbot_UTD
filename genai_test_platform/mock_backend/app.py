"""
Mock Backend API - For testing generated test cases
"""
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import random

app = FastAPI(title="Mock Backend API", version="1.0.0")

users_db = {}
transfers_db = {}
accounts_db = {
    "ACC001": {"id": "ACC001", "balance": 1000.00, "owner": "user1"},
    "ACC002": {"id": "ACC002", "balance": 500.00, "owner": "user2"},
    "ACC003": {"id": "ACC003", "balance": 2000.00, "owner": "user3"}
}

user_id_counter = 1
transfer_id_counter = 1

class User(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None

class Transfer(BaseModel):
    from_account: str
    to_account: str
    amount: float

class Account(BaseModel):
    id: str
    balance: float
    owner: str


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/api/v1/users")
async def list_users(authorization: Optional[str] = Header(None)):
    """List all users"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    return {
        "users": list(users_db.values()),
        "count": len(users_db)
    }

@app.get("/api/v1/users/{user_id}")
async def get_user(user_id: str, authorization: Optional[str] = Header(None)):
    """Get user by ID"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return users_db[user_id]

@app.post("/api/v1/users", status_code=201)
async def create_user(user: User, authorization: Optional[str] = Header(None)):
    """Create a new user"""
    global user_id_counter
    
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if "@" not in user.email:
        raise HTTPException(status_code=400, detail="Invalid email format")
    
    for existing_user in users_db.values():
        if existing_user["username"] == user.username:
            raise HTTPException(status_code=409, detail="Username already exists")
    
    user_id = f"USER{user_id_counter:03d}"
    user_id_counter += 1
    
    user_data = {
        "id": user_id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "created_at": datetime.now().isoformat()
    }
    
    users_db[user_id] = user_data
    
    return user_data

@app.put("/api/v1/users/{user_id}")
async def update_user(user_id: str, user: User, authorization: Optional[str] = Header(None)):
    """Update user"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    users_db[user_id].update({
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "updated_at": datetime.now().isoformat()
    })
    
    return users_db[user_id]

@app.delete("/api/v1/users/{user_id}", status_code=204)
async def delete_user(user_id: str, authorization: Optional[str] = Header(None)):
    """Delete user"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    del users_db[user_id]
    return None

@app.get("/api/v1/transfers")
async def list_transfers(authorization: Optional[str] = Header(None)):
    """List all transfers"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    return {
        "transfers": list(transfers_db.values()),
        "count": len(transfers_db)
    }

@app.get("/api/v1/transfers/{transfer_id}")
async def get_transfer(transfer_id: str, authorization: Optional[str] = Header(None)):
    """Get transfer by ID"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if transfer_id not in transfers_db:
        raise HTTPException(status_code=404, detail="Transfer not found")
    
    return transfers_db[transfer_id]

@app.post("/api/v1/transfers", status_code=201)
async def create_transfer(transfer: Transfer, authorization: Optional[str] = Header(None)):
    """Create a new transfer"""
    global transfer_id_counter
    
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if transfer.from_account not in accounts_db:
        raise HTTPException(status_code=404, detail="Source account not found")
    
    if transfer.to_account not in accounts_db:
        raise HTTPException(status_code=404, detail="Destination account not found")
    
    if transfer.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    if accounts_db[transfer.from_account]["balance"] < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    transfer_id = f"TRF{transfer_id_counter:06d}"
    transfer_id_counter += 1
    
    transfer_data = {
        "id": transfer_id,
        "from_account": transfer.from_account,
        "to_account": transfer.to_account,
        "amount": transfer.amount,
        "status": "COMPLETED",
        "created_at": datetime.now().isoformat()
    }
    
    accounts_db[transfer.from_account]["balance"] -= transfer.amount
    accounts_db[transfer.to_account]["balance"] += transfer.amount
    
    transfers_db[transfer_id] = transfer_data
    
    return transfer_data

@app.get("/api/v1/accounts")
async def list_accounts(authorization: Optional[str] = Header(None)):
    """List all accounts"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    return {
        "accounts": list(accounts_db.values()),
        "count": len(accounts_db)
    }

@app.get("/api/v1/accounts/{account_id}")
async def get_account(account_id: str, authorization: Optional[str] = Header(None)):
    """Get account by ID"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if account_id not in accounts_db:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return accounts_db[account_id]

@app.get("/api/v1/accounts/{account_id}/balance")
async def get_account_balance(account_id: str, authorization: Optional[str] = Header(None)):
    """Get account balance"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization required")
    
    if account_id not in accounts_db:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return {
        "account_id": account_id,
        "balance": accounts_db[account_id]["balance"],
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/status")
async def get_status():
    """Get API status"""
    return {
        "status": "operational",
        "users_count": len(users_db),
        "transfers_count": len(transfers_db),
        "accounts_count": len(accounts_db),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/auth/login")
async def login(username: str, password: str):
    """Mock login endpoint"""
    if username and password:
        return {
            "token": f"mock_token_{random.randint(1000, 9999)}",
            "user_id": f"USER{random.randint(1, 100):03d}",
            "expires_in": 3600
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/api/v1/ping")
async def ping():
    """Simple ping endpoint"""
    return {"message": "pong"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)
