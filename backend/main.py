from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine
from models.lead import Lead
from models.lead import Base
from routes import leads, approval, email

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Xarka Outbound Intelligence Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads.router)
app.include_router(approval.router)
app.include_router(email.router)

@app.get("/")
def root():
    return {"message": "Xarka Outbound Engine is running!"}