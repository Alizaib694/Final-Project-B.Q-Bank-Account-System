from fastapi import FastAPI, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

users = {}      # username -> password
accounts = {}   # username -> account details

@app.post("/register")
def register(username: str = Form(...), password: str = Form(...)):
    if username in users:
        raise HTTPException(status_code=400, detail="User already exists")
    if len(username) < 3 or len(password) < 7:
        raise HTTPException(status_code=400, detail="Username ≥3 chars and password ≥7 chars required")
    users[username] = password
    return {"message": "Registered successfully"}

@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    if username not in users or users[username] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful"}

@app.post("/open_account")
def open_account(
    username: str = Form(...),
    full_name: str = Form(...),
    address: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    dob: str = Form(...),
    national_id: str = Form(...),
    occupation: str = Form(...),
    income: str = Form(...),
    guardian_name: str = Form(...),
    guardian_contact: str = Form(...),
    branch: str = Form(...),
    account_type: str = Form(...),
    nominee_name: str = Form(...),
    nominee_relation: str = Form(...),
    extra_notes: str = Form(...),
):
    accounts[username] = {
        "full_name": full_name,
        "address": address,
        "phone": phone,
        "email": email,
        "dob": dob,
        "national_id": national_id,
        "occupation": occupation,
        "income": income,
        "guardian_name": guardian_name,
        "guardian_contact": guardian_contact,
        "branch": branch,
        "account_type": account_type,
        "nominee_name": nominee_name,
        "nominee_relation": nominee_relation,
        "extra_notes": extra_notes,
        "balance": 0.0,
        "debit_card_ordered": False,
        "recent_transactions": [],
        "warnings": []
    }
    return {"message": "Your account has been opened"}

@app.get("/dashboard")
def dashboard(username: str):
    if username not in accounts:
        raise HTTPException(status_code=404, detail="No account found")
    return accounts[username]

@app.post("/transaction")
def transaction(username: str = Form(...), type: str = Form(...), amount: float = Form(...)):
    if username not in accounts:
        raise HTTPException(status_code=404, detail="No account found")
    if type == "deposit":
        accounts[username]["balance"] += amount
        accounts[username]["recent_transactions"].append(f"Deposited ${amount}")
        return {"message": f"Deposited ${amount} successfully", "balance": accounts[username]["balance"]}
    elif type == "withdraw":
        if accounts[username]["balance"] < amount:
            raise HTTPException(status_code=400, detail="Insufficient funds")
        accounts[username]["balance"] -= amount
        accounts[username]["recent_transactions"].append(f"Withdrew ${amount}")
        return {"message": f"Withdrew ${amount} successfully", "balance": accounts[username]["balance"]}
    else:
        raise HTTPException(status_code=400, detail="Invalid transaction type")

@app.post("/pay_bill")
def pay_bill(username: str = Form(...), bill_name: str = Form(...), amount: float = Form(...)):
    if username not in accounts:
        raise HTTPException(status_code=404, detail="No account found")
    if accounts[username]["balance"] < amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    accounts[username]["balance"] -= amount
    accounts[username]["recent_transactions"].append(f"Paid {bill_name} bill of ${amount}")
    return {"message": f"Paid {bill_name} bill of ${amount}", "balance": accounts[username]["balance"]}
