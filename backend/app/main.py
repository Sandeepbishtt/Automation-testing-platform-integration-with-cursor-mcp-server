from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import diff_analysis, test_generation, gitlab_integration, jira_integration

app = FastAPI(title="AI Testing Platform", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],  # Angular dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(diff_analysis.router)
app.include_router(test_generation.router)
app.include_router(gitlab_integration.router)
app.include_router(jira_integration.router)

@app.get("/")
async def root():
    return {"message": "AI Testing Platform API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "services": ["qdrant", "postgres", "redis", "minio"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
