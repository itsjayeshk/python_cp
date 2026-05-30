# Animal Akinator — Flask Backend

## Project Structure

```
animal-akinator/
├── app.py           # Flask backend (Groq API)
├── index.html       # Frontend (open in browser)
├── requirements.txt
├── .env             # Your API key (create this)
└── .env.example
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your Groq API key
```bash
cp .env.example .env
# Edit .env and paste your Groq API key
```

### 3. Run the backend
```bash
python app.py
```
Backend runs at: http://localhost:5000

### 4. Open the frontend
Just open `index.html` in your browser — no server needed for the frontend.

---

## API Endpoints

### POST /start
Start a new game. Returns the first question.

**Response:**
```json
{
  "reply": "Is it a mammal?",
  "messages": [...]
}
```

### POST /chat
Send a user answer and get the next question.

**Request body:**
```json
{
  "message": "Yes",
  "history": [ {"role": "user", "content": "..."}, ... ]
}
```

**Response:**
```json
{
  "reply": "Does it have stripes?",
  "history": [...]
}
```

---

## How It Works

- The frontend sends the **full conversation history** with every request.
- The backend prepends the system prompt and calls Groq's `llama-3.3-70b-versatile`.
- The AI maintains game state through the conversation history — no database needed.
