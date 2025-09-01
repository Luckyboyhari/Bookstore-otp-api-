from fastapi import FastAPI
from .database import Base, engine
from .routers import auth_routes, book_routes

app = FastAPI(title="Bookstore API (OTP + JWT)")

# Create tables at startup (simple for beginners; in real apps use Alembic migrations)
Base.metadata.create_all(bind=engine)

app.include_router(auth_routes.router)
app.include_router(book_routes.router)

@app.get("/")
def root():
    return {"message": "Welcome to Bookstore API. See /docs for Swagger UI."}
