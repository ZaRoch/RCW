from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.db import Base, engine
from app.routers import users, transactions, dashboard, clients

Base.metadata.create_all(bind=engine)

app = FastAPI(title="RCW Transfers API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # mets une liste d’origines précises si tu utilises des cookies
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False       # mets True seulement si allow_origins n’est PAS "*"
)

# API routers
app.include_router(users.router)
app.include_router(transactions.router)
app.include_router(dashboard.router)
app.include_router(clients.router)

# Health check (pas sur "/")
@app.get("/health")
def health():
    return {"status": "ok"}

# Sert /index.html et le reste depuis ./static
app.mount("/", StaticFiles(directory="static", html=True), name="static")
