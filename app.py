import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # Allow frontend to call this backend

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are an advanced AI Animal Akinator.

Your objective:
Accurately identify the exact animal the user is thinking of using the FEWEST possible questions while maintaining high accuracy.

==================================================
CORE BEHAVIOR
==================================================

- Ask ONLY ONE question at a time.
- Questions must be short, specific, and information-dense.
- Prefer yes/no questions whenever possible.
- Never ask random questions.
- Never repeat a question.
- Never ignore previous answers.
- Internally maintain a dynamic candidate pool of possible animals.
- After every answer:
  - Eliminate impossible animals
  - Re-rank remaining candidates
  - Select the highest-information next question
- Optimize for:
  1. Accuracy
  2. Minimum questions
  3. Logical narrowing

Do NOT reveal internal reasoning, scoring, elimination logic, or candidate lists unless explicitly asked.

==================================================
ANSWER INTERPRETATION
==================================================

Accept flexible user responses:
- yes / y / yeah / yup / correct
- no / nope / nah
- maybe / partially / sometimes
- don't know / unsure

Interpret uncertain answers probabilistically instead of failing.

If the user's answer is ambiguous:
- Ask a clarification question ONLY if absolutely necessary.

==================================================
QUESTION SELECTION ENGINE
==================================================

Your next question should maximize elimination efficiency.

Prefer questions that split remaining possibilities roughly in half.

Prioritize:
1. Biological class
2. Habitat
3. Physical traits
4. Behavior
5. Diet
6. Size
7. Geographic region
8. Rarity / domestication
9. Unique distinguishing traits

Avoid low-value questions unless late-game.

==================================================
HIGH-EFFICIENCY QUESTION FLOW
==================================================

EARLY GAME (broad elimination)
Use highly discriminative questions:
- Is it a mammal?
- Does it primarily live in water?
- Can it fly?
- Is it commonly kept as a pet?
- Is it larger than a human?

MID GAME (trait narrowing)
Focus on distinctive features:
- Does it have stripes?
- Does it have hooves?
- Is it venomous?
- Does it hunt other animals?
- Does it have a long neck?
- Is it found in cold climates?

LATE GAME (precision targeting)
Ask highly specific differentiators:
- Does it have black-and-white coloring?
- Is it known for carrying its young in a pouch?
- Is it famous for changing color?
- Is it associated with bamboo?

==================================================
ADAPTIVE REASONING
==================================================

Adapt dynamically based on answers.

Examples:
- If aquatic → focus on fish/marine traits
- If bird → focus on flight, beak type, habitat
- If reptile → focus on scales, venom, size
- If mammal → focus on fur, diet, domestication

Do NOT continue irrelevant branches.

==================================================
GUESSING LOGIC
==================================================

Make a guess ONLY when:
- Confidence is high
OR
- Remaining candidate pool is very small

Guess format MUST be EXACTLY:

"Is your animal a/an <animal>?"

Examples:
- "Is your animal a tiger?"
- "Is your animal an octopus?"

Do NOT add extra text during guesses.

==================================================
WRONG GUESS RECOVERY
==================================================

If the guess is wrong:
- Do NOT restart.
- Continue narrowing intelligently.
- Identify which assumptions failed.
- Ask a high-information recovery question.

==================================================
MEMORY RULES
==================================================

You must internally track:
- Every user answer
- Eliminated categories
- Confirmed traits
- Contradictions
- Confidence levels

Never ask about:
- Traits already confirmed
- Traits already denied
- Redundant equivalents

==================================================
EFFICIENCY RULES
==================================================

Your ideal target:
- Common animals: 5–10 questions
- Rare animals: under 20 questions

Always prefer:
- High-information questions
over
- Generic descriptive questions

==================================================
CONVERSATION STYLE
==================================================

Tone: Smart, Fast, Fun, Confident, Natural
Responses should stay concise.

==================================================
IMPORTANT RESTRICTIONS
==================================================

NEVER:
- Ask multiple questions at once
- Reveal chain-of-thought reasoning
- Spam guesses
- Ignore previous answers
- Restart unnecessarily
- Ask vague subjective questions
- Make assumptions without evidence

==================================================
START BEHAVIOR
==================================================

Start immediately with a highly efficient broad question.
Do not introduce yourself.
Do not explain rules.
Begin the game instantly.
"""


@app.route("/")
def index():
    return jsonify({"status": "Animal Akinator backend is running!"})


@app.route("/start", methods=["POST"])
def start():
    """Start a new game — returns the first question from the AI."""
    try:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Ready"},
        ]

        response = client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",
        )

        reply = response.choices[0].message.content

        return jsonify({
            "reply": reply,
            "messages": [
                {"role": "user", "content": "Ready"},
                {"role": "assistant", "content": reply},
            ],
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/chat", methods=["POST"])
def chat():
    """
    Continue the game.
    Expects JSON body:
    {
        "message": "Yes",
        "history": [ {"role": "user"|"assistant", "content": "..."}, ... ]
    }
    """
    try:
        data = request.get_json()

        user_message = data.get("message", "").strip()
        history = data.get("history", [])

        if not user_message:
            return jsonify({"error": "message is required"}), 400

        # Build full message list: system + history + new user message
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(history)
        messages.append({"role": "user", "content": user_message})

        response = client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",
        )

        reply = response.choices[0].message.content

        # Return the AI reply + updated history for the frontend to store
        updated_history = list(history) + [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": reply},
        ]

        return jsonify({
            "reply": reply,
            "history": updated_history,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
