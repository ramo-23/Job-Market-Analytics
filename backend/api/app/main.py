from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

try:
    # Preferred explicit top-level import to match project run modes
    from routes import kpis, salary, companies, roles
except Exception:
    # Fallback when running as a package (e.g. `python -m app.main`)
    from app.routes import kpis, salary, companies, roles

app = FastAPI(
    title="Job Market Analytics API",
    description="API for job market analytics and insights",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers with explicit prefixes and tags (required by project)
app.include_router(kpis.router, prefix="/kpis", tags=["KPIs"])
app.include_router(salary.router, prefix="/salary", tags=["Salary"])
app.include_router(companies.router, prefix="/companies", tags=["Companies"])
app.include_router(roles.router, prefix="/roles", tags=["Roles"])


@app.get("/", tags=["Health"])
async def health_check():
    """Root health check endpoint"""
    return {
        "status": "healthy",
        "message": "Job Market Analytics API is running"
    }
