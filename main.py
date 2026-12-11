from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from simulation import run_simulation
from theory import mm1k_theory
from statistics import replication_summary

app = FastAPI(title="Router Simulator API", version="1.0.0")

# Restrict this to your deployed frontend origin when you publish the project.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimulationRequest(BaseModel):
    lambda_: float = Field(default=0.5, alias="lambda", gt=0)
    mu: float = Field(default=1.0, gt=0)
    K: int = Field(default=3, ge=1)
    N: int = Field(default=50, ge=1)
    seed: int = 42
    replications: int = Field(default=100, ge=1, le=10000)

class TheoryRequest(BaseModel):
    lambda_: float = Field(default=0.5, alias="lambda", gt=0)
    mu: float = Field(default=1.0, gt=0)
    K: int = Field(default=3, ge=1)

@app.get("/api/health")
def health():
    return {"status": "ok", "message": "Router Simulator backend is running"}

@app.post("/api/theory")
def theory_endpoint(request: TheoryRequest):
    return mm1k_theory(request.lambda_, request.mu, request.K)

@app.post("/api/simulate")
def simulate_endpoint(request: SimulationRequest):
    result = run_simulation(
        lam=request.lambda_,
        mu=request.mu,
        capacity=request.K,
        packet_count=request.N,
        seed=request.seed,
    )
    theoretical = mm1k_theory(request.lambda_, request.mu, request.K)
    confidence = replication_summary(
        lam=request.lambda_,
        mu=request.mu,
        capacity=request.K,
        packet_count=request.N,
        replications=request.replications,
        base_seed=request.seed,
    )
    result["theory"] = theoretical
    result["confidence"] = confidence
    return result
