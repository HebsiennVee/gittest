from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router as agent_router

app = FastAPI()

# ================== CORS CONFIG ==================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],          #  use specific domains in production
    allow_credentials=True,
    allow_methods=["*"],          
    allow_headers=["*"],          # Authorization, Content-Type, etc.
)

# ================== ROUTES ==================
app.include_router(agent_router)

# ================== RUN APP ==================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
