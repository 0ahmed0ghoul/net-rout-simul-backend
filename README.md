# Router Simulator Backend

## 1. Create and activate a virtual environment

Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

## 2. Install dependencies
```powershell
pip install -r requirements.txt
```

## 3. Start the API
```powershell
uvicorn main:app --reload
```

API: http://127.0.0.1:8000  
Interactive API documentation: http://127.0.0.1:8000/docs  
Health check: http://127.0.0.1:8000/api/health

## 4. Frontend configuration

Set the Lovable/Vite environment variable:
```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

The frontend should POST to:
- `/api/simulate`
- `/api/theory`

JSON request field names are `lambda`, `mu`, `K`, `N`, `seed`, and `replications`.

## Notes
- The first packet arrives at time zero.
- Inter-arrival and service durations are exponential.
- A service duration is generated for every packet, including rejected packets.
- Accepted packets use a single FIFO server and finite capacity K.
- The confidence interval currently uses a 1.96 normal approximation.
