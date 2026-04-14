## Complete guide to run this Electric Motors app

### 1. Prerequisites
- Python installed
- Flask installed (`pip install flask`)
- Run from the project folder: `C:\Users\Haier\OneDrive\Desktop\chat model\Electric Motors> `

---

### 2. Project structure
Key files:
- app.py — Flask app entrypoint
- `src/routes/__init__.py` — API blueprint with `url_prefix="/api"`
- `src/routes/chat.py` — POST `/api/chat` route
- `static/js/script.js` — frontend fetch call
- `templates/index.html` — frontend page
- `data/data.json` — troubleshooting data

---

### 3. How to start the server
Open a terminal and run:

```powershell
cd "c:\Users\Super\Desktop\chat model\Electric Motors"
python app.py
```

Expected output:
- `Loaded 3 records from ...`
- `Starting Electric Motors Chatbot API on 0.0.0.0:5000`
- `Running on http://127.0.0.1:5000`

---

### 4. Open the app
In your browser go to:

- Frontend: `http://127.0.0.1:5000`
- Health: `http://127.0.0.1:5000/health`

---

### 5. Correct API endpoint
The app uses this API endpoint:

```http
POST http://localhost:5000/api/chat
```

And the request body should be JSON:

```json
{
  "message": "motor overheating"
}
```

---

### 6. Fix applied
I corrected the frontend request URL in:

- `static/js/script.js`

Changed:

```js
fetch('/chat', { ... })
```

to:

```js
fetch('/api/chat', { ... })
```

This matches the Flask blueprint route defined with `url_prefix="/api"`.

---

### 7. Why it failed before
The browser was calling:

- `POST /chat`

But the Flask server only exposed:

- `POST /api/chat`

That mismatch caused the `404` and the "Connection error — Server error: 404" message.

---

### 8. Manual API test
You can test the endpoint with `curl`:

```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"motor heat"}'
```

---

### 9. Summary of what was done
- Verified app.py starts the Flask server properly
- Confirmed the route is registered under `/api/chat`
- Found the frontend was incorrectly calling `/chat`
- Updated `static/js/script.js` to request `/api/chat`
- Provided the correct run command and endpoint

If you want, I can also create a `README.md` in the repo with these exact instructions.