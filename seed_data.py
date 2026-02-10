"""
Seed script to populate the database with sample transactions for demo.
Adds data for January 2026 and February 2026 (current month).
"""
import requests
import random
from datetime import datetime, timedelta

API_BASE = "http://localhost:8000/api/v1"

# ── Step 1: Set monthly income ──
print("💵 Setting monthly income to ₹75,000...")
r = requests.patch(f"{API_BASE}/settings/income", json={"monthly_income": 75000})
print(f"  → {r.json()}")

# ── Step 2: Sample transactions ──
# January 2026 transactions
january_transactions = [
    # Food & Dining
    {"amount": 450, "description": "Swiggy order - Biryani", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-01-03T12:30:00"},
    {"amount": 320, "description": "Zomato - Pizza delivery", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-01-07T19:00:00"},
    {"amount": 1200, "description": "Dinner at Barbeque Nation", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-01-12T20:00:00"},
    {"amount": 180, "description": "Tea and snacks at cafe", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-01-15T16:00:00"},
    {"amount": 550, "description": "Swiggy order - Chinese food", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-01-20T13:00:00"},
    {"amount": 800, "description": "Dominos pizza party", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-01-25T18:00:00"},
    {"amount": 3500, "description": "Monthly groceries from BigBasket", "transaction_type": "debit", "category": "Groceries", "transaction_date": "2026-01-05T10:00:00"},
    {"amount": 1800, "description": "Vegetables and fruits weekly", "transaction_type": "debit", "category": "Groceries", "transaction_date": "2026-01-18T09:00:00"},
    # Transport
    {"amount": 250, "description": "Uber ride to office", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-01-06T08:30:00"},
    {"amount": 180, "description": "Ola auto to market", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-01-10T11:00:00"},
    {"amount": 2500, "description": "Petrol for bike", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-01-14T17:00:00"},
    {"amount": 350, "description": "Uber ride", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-01-22T09:00:00"},
    # Bills & Utilities
    {"amount": 1500, "description": "Electricity bill payment", "transaction_type": "debit", "category": "Bills & Utilities", "transaction_date": "2026-01-08T10:00:00"},
    {"amount": 799, "description": "Jio mobile recharge", "transaction_type": "debit", "category": "Bills & Utilities", "transaction_date": "2026-01-01T10:00:00"},
    {"amount": 599, "description": "Netflix subscription", "transaction_type": "debit", "category": "Entertainment", "transaction_date": "2026-01-02T00:00:00"},
    {"amount": 15000, "description": "House rent payment", "transaction_type": "debit", "category": "Bills & Utilities", "transaction_date": "2026-01-01T09:00:00"},
    # Shopping
    {"amount": 2500, "description": "Amazon - Bluetooth headphones", "transaction_type": "debit", "category": "Shopping", "transaction_date": "2026-01-09T14:00:00"},
    {"amount": 1800, "description": "Flipkart - T-shirts", "transaction_type": "debit", "category": "Shopping", "transaction_date": "2026-01-16T15:00:00"},
    # Healthcare
    {"amount": 500, "description": "Apollo pharmacy medicines", "transaction_type": "debit", "category": "Healthcare", "transaction_date": "2026-01-11T12:00:00"},
    # Entertainment
    {"amount": 700, "description": "Movie tickets - PVR", "transaction_type": "debit", "category": "Entertainment", "transaction_date": "2026-01-19T18:00:00"},
    {"amount": 300, "description": "Spotify premium", "transaction_type": "debit", "category": "Entertainment", "transaction_date": "2026-01-02T00:00:00"},
    # Income
    {"amount": 75000, "description": "Monthly salary credited", "transaction_type": "credit", "category": "Salary", "transaction_date": "2026-01-01T09:00:00"},
]

# February 2026 transactions (current month - higher food spending to show trends)
february_transactions = [
    # Food & Dining (higher than January to show rising trend)
    {"amount": 520, "description": "Swiggy order - Butter chicken", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-02-02T13:00:00"},
    {"amount": 380, "description": "Zomato - Burger King", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-02-04T19:30:00"},
    {"amount": 1500, "description": "Birthday dinner at restaurant", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-02-06T20:00:00"},
    {"amount": 250, "description": "Coffee at Starbucks", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-02-07T10:00:00"},
    {"amount": 650, "description": "Swiggy order - Thai food", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-02-08T12:30:00"},
    {"amount": 900, "description": "Team lunch at office", "transaction_type": "debit", "category": "Food & Dining", "transaction_date": "2026-02-09T13:00:00"},
    {"amount": 4200, "description": "Monthly groceries from BigBasket", "transaction_type": "debit", "category": "Groceries", "transaction_date": "2026-02-03T10:00:00"},
    {"amount": 2100, "description": "Vegetables and fruits from DMart", "transaction_type": "debit", "category": "Groceries", "transaction_date": "2026-02-08T09:00:00"},
    # Transport (slightly more)
    {"amount": 300, "description": "Uber ride to airport", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-02-01T06:00:00"},
    {"amount": 220, "description": "Ola auto to hospital", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-02-05T11:00:00"},
    {"amount": 2800, "description": "Petrol for bike", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-02-07T17:00:00"},
    {"amount": 400, "description": "Rapido bike taxi", "transaction_type": "debit", "category": "Transport", "transaction_date": "2026-02-09T08:30:00"},
    # Bills & Utilities
    {"amount": 1650, "description": "Electricity bill - winter AC usage", "transaction_type": "debit", "category": "Bills & Utilities", "transaction_date": "2026-02-05T10:00:00"},
    {"amount": 15000, "description": "House rent payment", "transaction_type": "debit", "category": "Bills & Utilities", "transaction_date": "2026-02-01T09:00:00"},
    {"amount": 599, "description": "Netflix subscription", "transaction_type": "debit", "category": "Entertainment", "transaction_date": "2026-02-01T00:00:00"},
    # Shopping (more than January)
    {"amount": 3500, "description": "Amazon - Wireless mouse and keyboard", "transaction_type": "debit", "category": "Shopping", "transaction_date": "2026-02-03T14:00:00"},
    {"amount": 2200, "description": "Myntra - Winter jacket", "transaction_type": "debit", "category": "Shopping", "transaction_date": "2026-02-06T16:00:00"},
    {"amount": 1500, "description": "Flipkart - Phone case and charger", "transaction_type": "debit", "category": "Shopping", "transaction_date": "2026-02-09T15:00:00"},
    # Healthcare
    {"amount": 800, "description": "Doctor consultation fee", "transaction_type": "debit", "category": "Healthcare", "transaction_date": "2026-02-04T10:00:00"},
    {"amount": 450, "description": "Pharmacy - vitamins", "transaction_type": "debit", "category": "Healthcare", "transaction_date": "2026-02-05T12:00:00"},
    # Entertainment
    {"amount": 850, "description": "Movie + popcorn IMAX", "transaction_type": "debit", "category": "Entertainment", "transaction_date": "2026-02-08T18:00:00"},
    {"amount": 300, "description": "Spotify premium", "transaction_type": "debit", "category": "Entertainment", "transaction_date": "2026-02-01T00:00:00"},
    # Education
    {"amount": 2000, "description": "Udemy course - Machine Learning", "transaction_type": "debit", "category": "Education", "transaction_date": "2026-02-02T20:00:00"},
    # Income
    {"amount": 75000, "description": "Monthly salary credited", "transaction_type": "credit", "category": "Salary", "transaction_date": "2026-02-01T09:00:00"},
]

# ── Step 3: Add all transactions ──
print("\n📊 Adding January 2026 transactions...")
for i, tx in enumerate(january_transactions, 1):
    r = requests.post(f"{API_BASE}/transactions/", json=tx)
    if r.status_code == 200:
        print(f"  ✅ [{i}/{len(january_transactions)}] {tx['description']} — ₹{tx['amount']}")
    else:
        print(f"  ❌ [{i}/{len(january_transactions)}] FAILED: {tx['description']} — {r.text}")

print(f"\n📊 Adding February 2026 transactions...")
for i, tx in enumerate(february_transactions, 1):
    r = requests.post(f"{API_BASE}/transactions/", json=tx)
    if r.status_code == 200:
        print(f"  ✅ [{i}/{len(february_transactions)}] {tx['description']} — ₹{tx['amount']}")
    else:
        print(f"  ❌ [{i}/{len(february_transactions)}] FAILED: {tx['description']} — {r.text}")

# ── Step 4: Add budgets ──
print("\n🎯 Adding monthly budgets...")
budgets = [
    {"category": "Food & Dining", "allocated_amount": 4000, "period": "2026-02"},
    {"category": "Transport", "allocated_amount": 4000, "period": "2026-02"},
    {"category": "Shopping", "allocated_amount": 5000, "period": "2026-02"},
    {"category": "Entertainment", "allocated_amount": 2000, "period": "2026-02"},
    {"category": "Bills & Utilities", "allocated_amount": 18000, "period": "2026-02"},
    {"category": "Groceries", "allocated_amount": 6000, "period": "2026-02"},
]

for b in budgets:
    r = requests.post(f"{API_BASE}/budgets/", json=b)
    if r.status_code == 200:
        print(f"  ✅ Budget: {b['category']} — ₹{b['allocated_amount']}")
    else:
        print(f"  ❌ Budget FAILED: {b['category']} — {r.text}")

# ── Step 5: Summary ──
print("\n" + "=" * 50)
print("✅ SEED DATA COMPLETE!")
print("=" * 50)

jan_expense = sum(t['amount'] for t in january_transactions if t['transaction_type'] == 'debit')
feb_expense = sum(t['amount'] for t in february_transactions if t['transaction_type'] == 'debit')

print(f"\n📅 January 2026:")
print(f"   Income:   ₹75,000")
print(f"   Expenses: ₹{jan_expense:,.0f}")
print(f"   Savings:  ₹{75000 - jan_expense:,.0f}")

print(f"\n📅 February 2026 (so far):")
print(f"   Income:   ₹75,000")
print(f"   Expenses: ₹{feb_expense:,.0f}")
print(f"   Savings:  ₹{75000 - feb_expense:,.0f}")

print(f"\n🔮 Trends to see:")
print(f"   Food & Dining: ₹{sum(t['amount'] for t in january_transactions if t.get('category') == 'Food & Dining'):,.0f} → ₹{sum(t['amount'] for t in february_transactions if t.get('category') == 'Food & Dining'):,.0f} (↑ RISING)")
print(f"   Shopping: ₹{sum(t['amount'] for t in january_transactions if t.get('category') == 'Shopping'):,.0f} → ₹{sum(t['amount'] for t in february_transactions if t.get('category') == 'Shopping'):,.0f} (↑ RISING)")
print(f"\n🌐 Open http://localhost:8501 to see the Reports page!")
