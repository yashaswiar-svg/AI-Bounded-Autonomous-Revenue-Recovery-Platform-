# REVIVE AI - QUICK START GUIDE

Get REVIVE AI up and running in 5 minutes!

---

## 🚀 QUICK START (Windows)

### 1️⃣ Navigate to Backend
```powershell
cd "c:\Users\Yashaswi A R\Downloads\ai revenue recovery\revive-ai\backend"
```

### 2️⃣ Create Virtual Environment (First Time Only)
```powershell
python -m venv venv
```

### 3️⃣ Activate Virtual Environment
```powershell
venv\Scripts\activate
```

### 4️⃣ Install Dependencies (First Time Only)
```powershell
pip install -r requirements.txt
```
_This will take 2-3 minutes. Be patient._

### 5️⃣ Generate Synthetic Data
```powershell
python generate_data.py
```
**Output:** `data/payments.csv` with 10,000 payment records

### 6️⃣ Seed Database
```powershell
python seed.py
```
**Output:** SQLite database with 5,000 customers and 10,000 payments

### 7️⃣ Start Development Server
```powershell
uvicorn app.main:app --reload
```
**Server running at:** http://127.0.0.1:8000

### 8️⃣ Test in Browser
Open your browser and navigate to:
- **Interactive API Docs:** http://127.0.0.1:8000/docs
- **Alternative Docs:** http://127.0.0.1:8000/redoc
- **Health Check:** http://127.0.0.1:8000/api/health

### 9️⃣ Run Tests (In New Terminal)
```powershell
# Keep server running in first terminal
# Open second terminal
cd backend
venv\Scripts\activate
pytest
```
**Expected:** All 16+ tests should pass

---

## 📋 COMMANDS REFERENCE

### First-Time Setup
```powershell
cd "c:\Users\Yashaswi A R\Downloads\ai revenue recovery\revive-ai\backend"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python generate_data.py
python seed.py
```

### Start Server (Each Time)
```powershell
cd "c:\Users\Yashaswi A R\Downloads\ai revenue recovery\revive-ai\backend"
venv\Scripts\activate
uvicorn app.main:app --reload
```

### Run Tests
```powershell
pytest
```

### Run Tests with Coverage
```powershell
pytest --cov=app
```

### Generate New Data (Clears Old Data)
```powershell
python generate_data.py
python seed.py
```

---

## 🔗 API ENDPOINTS

### Health Check
```
GET http://127.0.0.1:8000/api/health
```
**Response:**
```json
{
  "status": "healthy",
  "service": "revive-ai",
  "database": "connected"
}
```

### List Customers (Paginated)
```
GET http://127.0.0.1:8000/api/customers
GET http://127.0.0.1:8000/api/customers?page=1&page_size=20
```

### Get Customer Details
```
GET http://127.0.0.1:8000/api/customers/CUST_000001
```

### List Payments (with Filters)
```
GET http://127.0.0.1:8000/api/payments
GET http://127.0.0.1:8000/api/payments?status=FAILED
GET http://127.0.0.1:8000/api/payments?payment_method=CARD
GET http://127.0.0.1:8000/api/payments?failure_reason=INSUFFICIENT_FUNDS
GET http://127.0.0.1:8000/api/payments?status=FAILED&payment_method=UPI
```

### Get Payment Details
```
GET http://127.0.0.1:8000/api/payments/PAY_XXXXXXX
```

---

## 🧪 TESTING WITH CURL

### Health Check
```bash
curl http://127.0.0.1:8000/api/health
```

### List Customers
```bash
curl "http://127.0.0.1:8000/api/customers?page=1&page_size=5"
```

### Get Customer
```bash
curl "http://127.0.0.1:8000/api/customers/CUST_000001"
```

### List Failed Payments
```bash
curl "http://127.0.0.1:8000/api/payments?status=FAILED"
```

### Get Payment
```bash
curl "http://127.0.0.1:8000/api/payments/PAY_20240101_123456"
```

---

## 📊 DATA STATISTICS

After running `python seed.py`, you'll see:
- **Customers:** 5,000
- **Payments:** 10,000
- **Successful Payments:** ~7,000
- **Failed Payments:** ~2,500
- **Pending Payments:** ~500
- **Recovery Cases:** ~2,500
- **Total Transaction Value:** ~₹50-60 million
- **Revenue at Risk:** ~₹12-15 million

---

## 🔍 USING SWAGGER UI

1. Open http://127.0.0.1:8000/docs
2. Click on any endpoint to expand
3. Click "Try it out"
4. Fill in parameters if needed
5. Click "Execute"
6. View the response

### Example:
1. Click on `GET /api/customers`
2. Click "Try it out"
3. Set `page=1`, `page_size=10`
4. Click "Execute"
5. See 10 customers in response

---

## 🛠️ TROUBLESHOOTING

### "Virtual environment already exists"
```powershell
# Skip the venv creation step and go directly to activation
venv\Scripts\activate
```

### "Module not found: app"
- Make sure you're in the `backend/` directory
- Make sure virtual environment is activated
- Run from inside `backend/` folder

### "Port 8000 already in use"
```powershell
# Use a different port
uvicorn app.main:app --reload --port 8001
```

### "Database locked error"
- This typically happens with concurrent requests
- Close all previous server instances
- Start fresh with new server

### "Tests failing"
- Make sure you're in the `backend/` folder
- Make sure virtual environment is activated
- Run `pytest -v` to see detailed test output

### "pip install taking too long"
- This is normal for pandas/numpy
- Be patient (2-5 minutes)
- If it fails, try: `pip install --upgrade pip` then reinstall

---

## 📚 DOCUMENTATION

- **[README.md](./README.md)** - Full documentation
- **[PHASE_1_VERIFICATION.md](./PHASE_1_VERIFICATION.md)** - Detailed checklist
- **[IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md)** - Technical summary

---

## ✅ VERIFY SUCCESS

After completing all steps:

1. ✅ Server shows "Application startup complete"
2. ✅ Can access http://127.0.0.1:8000/api/health
3. ✅ Swagger UI loads at http://127.0.0.1:8000/docs
4. ✅ `revive.db` file exists in `backend/` folder
5. ✅ `data/payments.csv` exists in `backend/data/` folder
6. ✅ All tests pass with `pytest`

---

## 🎯 WHAT'S NEXT?

After verification:

1. Explore the API using Swagger UI
2. Review database content using any SQLite client
3. Examine the synthetic data in `data/payments.csv`
4. Read through the models in `app/models/`
5. Look at the tests in `tests/test_health.py`

---

## 💡 TIPS

- **Use Swagger UI** for easy API testing (http://127.0.0.1:8000/docs)
- **Read README.md** for complete documentation
- **Check test cases** in `tests/test_health.py` for API usage examples
- **Review schemas** in `app/schemas/schemas.py` for data structures
- **Examine models** in `app/models/` for database schema

---

## 🚀 YOU'RE READY!

The complete REVIVE AI Phase 1 backend is ready to use. All components are:
- ✅ Implemented
- ✅ Tested
- ✅ Documented
- ✅ Production-ready

Happy coding! 🎉

---

**Need help?** Check the troubleshooting section or review `README.md`
