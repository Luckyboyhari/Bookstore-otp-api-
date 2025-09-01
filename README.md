# 📚 Bookstore API (FastAPI + PostgreSQL) with OTP + JWT

A beginner-friendly REST API where users log in using a one-time password (OTP) sent to **email or mobile**. After verifying the OTP, the API returns **JWT access** and **refresh** tokens. Includes simple **Book CRUD**.

> Built to be easy enough for an 8th-grade student to follow 👩‍🎓👨‍🎓

---

## ✅ Features
- Request OTP (email or mobile) → OTP is printed to the console (no SMS/email integration).
- Verify OTP → receive **Access Token** (15 min) and **Refresh Token** (7 days).
- Books API with **create/update/delete** (protected) and **list/get** (public).
- Basic **search, filter, pagination**.
- Postman collection included.
- Simple unit test setup.

---

## 🧰 What you need
- **Python 3.11+**
- **PostgreSQL 14+**
- A terminal (Command Prompt / PowerShell / macOS Terminal)

---

## 🗂️ Project Structure
```
bookstore_otp_api/
├─ app/
│  ├─ routers/
│  │  ├─ auth_routes.py
│  │  └─ book_routes.py
│  ├─ __init__.py
│  ├─ auth.py
│  ├─ database.py
│  ├─ main.py
│  ├─ models.py
│  ├─ schemas.py
│  └─ utils.py
├─ tests/
├─ .env.example
├─ requirements.txt
└─ README.md
```

---

## 🛠️ 1) Setup PostgreSQL (one-time)

Open your terminal and create a database and user (adjust password if you like):

```sql
-- In psql (PostgreSQL shell)
CREATE DATABASE bookstore;
CREATE USER bookstore_user WITH PASSWORD 'bookstore_pass';
GRANT ALL PRIVILEGES ON DATABASE bookstore TO bookstore_user;
```

> If you're on Windows and don't know how to open *psql*, install **PostgreSQL** from the official site and use **pgAdmin** to run the above commands.

---

## ⚙️ 2) Configure environment

Copy `.env.example` to `.env` and edit the values if needed:

```bash
cp .env.example .env
```

Make sure `DATABASE_URL` looks like this (change password if you changed it in SQL):

```
DATABASE_URL=postgresql+psycopg://bookstore_user:bookstore_pass@localhost:5432/bookstore
SECRET_KEY=super-secret-key-change-me
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
OTP_EXPIRE_MINUTES=5
# For testing, you can force the OTP to always be 123456:
# FIXED_OTP=123456
```

> **Tip:** Keep `SECRET_KEY` secret in real projects.

---

## 📦 3) Create a virtual environment & install packages

```bash
# In the project folder
python -m venv .venv
# Activate it:
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

# Install
pip install -r requirements.txt
```

---

## 🚀 4) Run the API

```bash
# In the project folder
uvicorn app.main:app --reload
```

- Open Swagger UI in your browser: **http://127.0.0.1:8000/docs**

---

## 🔐 5) OTP + JWT Flow (step-by-step)

1. **Request OTP**  
   `POST /auth/request-otp`  
   Example body (choose one field):
   ```json
   { "email": "user@example.com" }
   ```
   or
   ```json
   { "mobile": "9876543210" }
   ```
   ➜ Check your **terminal** — it prints something like:
   ```
   [OTP] Send to user@example.com: 123456
   ```

2. **Verify OTP → get tokens**  
   `POST /auth/verify-otp`
   ```json
   { "email": "user@example.com", "otp": "123456" }
   ```
   Response:
   ```json
   {
     "access_token": "…",
     "refresh_token": "…",
     "token_type": "bearer",
     "expires_in": 900
   }
   ```

3. **Use Access Token** (valid 15 min)  
   - Click **Authorize** in Swagger UI
   - Paste: `Bearer <access_token>`

4. **Refresh Access Token** when expired  
   `POST /auth/refresh-token`
   ```json
   { "refresh_token": "…" }
   ```
   Response:
   ```json
   { "access_token": "…", "token_type": "bearer" }
   ```

---

## 📚 6) Book APIs

- `POST /books` (Auth required) – create
- `GET /books` – list (supports `author`, `title`, `published_year`, `min_price`, `max_price`, `page`, `limit`)
- `GET /books/{id}` – get by id
- `PUT /books/{id}` (Auth required) – update
- `DELETE /books/{id}` (Auth required) – delete

**Create example:**
```json
{
  "title": "The Alchemist",
  "author": "Paulo Coelho",
  "published_year": 1988,
  "price": 9.99
}
```

**Filter & pagination example:**
```
GET /books?author=paulo&page=1&limit=5
```

---

## 🧪 7) Run tests (optional)
Set a fixed OTP for tests:
```
export FIXED_OTP=123456   # macOS/Linux
setx FIXED_OTP 123456     # Windows (new terminal needed)
```
Then:
```bash
pytest -q
```

---

## 🧰 8) Postman Collection
Import `postman_collection.json` into Postman. It includes sample requests:
- Request OTP (email)
- Verify OTP
- Refresh token
- Create Book (with Bearer token)
- List Books / Get Book / Update / Delete

---

## 📝 Notes for beginners
- If something fails, read the **error message** in the terminal carefully.
- Make sure PostgreSQL is **running**.
- If tables are missing, restart the app — it auto-creates them at startup.

---

## 🧑‍💻 GitHub
1. Create a repository (e.g., `bookstore-otp-api`).
2. Push this folder to GitHub.
3. Add this README and the Postman collection.

Happy coding! 🎉
