from flask import Flask, render_template, request, jsonify, session
import re
import math
import uuid

app = Flask(__name__)
app.secret_key = "zmien-ten-klucz-na-cos-losowego-123"  # Zmień to na swój tajny klucz

# ============================================================
#  BAZA WIEDZY BOTA — tutaj dodajesz nowe odpowiedzi
# ============================================================
KNOWLEDGE_BASE = {
    # Pytania o bota
    "jak masz na imię": "Jestem {bot_name} — Twój osobisty asystent AI! 🤖",
    "jak się nazywasz": "Nazywam się {bot_name}. Miło mi Cię poznać!",
    "kim jesteś": "Jestem {bot_name}, prosty chatbot AI stworzony w Pythonie i Flask. Mogę odpowiadać na pytania, liczyć i rozmawiać z Tobą!",
    "co potrafisz": "Potrafię: odpowiadać na pytania ogólne, wykonywać obliczenia matematyczne, rozmawiać o różnych tematach. Zapytaj mnie o cokolwiek!",
    "kto cię stworzył": "Zostałem stworzony przez programistę używającego Pythona i Flask. Mój frontend to HTML, CSS i JavaScript.",

    # Pytania ogólnowiedzowe
    "stolica polski": "Stolicą Polski jest Warszawa — piękne miasto nad Wisłą! 🏙️",
    "stolica francji": "Stolicą Francji jest Paryż — miasto miłości i wieży Eiffla! 🗼",
    "stolica niemiec": "Stolicą Niemiec jest Berlin.",
    "stolica włoch": "Stolicą Włoch jest Rzym — wieczne miasto! 🏛️",
    "stolica hiszpanii": "Stolicą Hiszpanii jest Madryt.",
    "stolica anglii": "Stolicą Anglii (i Wielkiej Brytanii) jest Londyn. 🎡",

    # Geografia
    "najwyższa góra": "Najwyższą górą świata jest Mount Everest (8 848,86 m n.p.m.) w Himalajach. 🏔️",
    "najdłuższa rzeka": "Najdłuższą rzeką świata jest Nil w Afryce (ok. 6 650 km).",
    "największy ocean": "Największym oceanem jest Ocean Spokojny (Pacyfik) — zajmuje ponad 165 mln km².",

    # Nauka
    "ile planet ma układ słoneczny": "Układ Słoneczny ma 8 planet: Merkury, Wenus, Ziemia, Mars, Jowisz, Saturn, Uran i Neptun. 🪐",
    "z czego zbudowana jest woda": "Woda (H₂O) zbudowana jest z dwóch atomów wodoru i jednego atomu tlenu.",
    "co to jest dna": "DNA (kwas deoksyrybonukleinowy) to cząsteczka zawierająca informację genetyczną organizmów żywych.",

    # Technologia
    "co to jest python": "Python to popularny, czytelny język programowania. Używasz go teraz w tym projekcie! 🐍",
    "co to jest flask": "Flask to lekki framework webowy dla Pythona. Dzięki niemu ten chatbot działa jako aplikacja webowa!",
    "co to jest html": "HTML (HyperText Markup Language) to język znaczników używany do tworzenia stron internetowych.",
    "co to jest css": "CSS (Cascading Style Sheets) to język do stylizowania wyglądu stron internetowych.",
    "co to jest javascript": "JavaScript to język programowania działający w przeglądarce — odpowiada za interaktywność stron.",
    "co to jest api": "API (Application Programming Interface) to interfejs pozwalający różnym programom na komunikację ze sobą.",

    # Małe rozmowy
    "cześć": "Cześć! Jak mogę Ci pomóc? 😊",
    "hej": "Hej! W czym mogę pomóc?",
    "hello": "Hello! How can I help you? (Rozumiem też po polsku 😊)",
    "dzień dobry": "Dzień dobry! Jak mogę służyć?",
    "dobry wieczór": "Dobry wieczór! W czym mogę pomóc?",
    "jak się masz": "Mam się świetnie, jestem gotowy do działania! A Ty? 😄",
    "co słychać": "U mnie dobrze! Jestem gotowy odpowiadać na Twoje pytania.",
    "dziękuję": "Nie ma za co! Chętnie pomogę w czymś jeszcze. 😊",
    "dzięki": "Proszę bardzo! Daj znać jeśli potrzebujesz czegoś więcej. 👍",
    "do widzenia": "Do widzenia! Miło było porozmawiać. 👋",
    "pa": "Pa pa! Wróć kiedy będziesz chciał pogadać. 😊",
    "dobranoc": "Dobranoc! Słodkich snów 🌙",

    # Ciekawostki
    "powiedz mi ciekawostkę": "Ciekawostka: Ośmiornice mają trzy serca i niebieskawą krew! 🐙",
    "ciekawostka": "Wiedziałeś, że miód nigdy się nie psuje? W egipskich grobowcach znaleziono 3000-letni miód, który był wciąż jadalny! 🍯",
    "żart": "Dlaczego programiści nie lubią natury? Bo ma za dużo bugów! 🐛😄",
    "dowcip": "Jak nazywa się programista bez pracy? Bezrobotny. Jak się nazywa programista z pracą? Szczęśliwy bug-fixator! 😄",
}

# ============================================================
#  LOGIKA BOTA
# ============================================================
def normalize(text):
    """Usuwa znaki specjalne, zamienia na małe litery."""
    text = text.lower().strip()
    text = re.sub(r'[?!.,;:"\'()]', '', text)
    return text

def calculate(text):
    """Próbuje wykonać obliczenie matematyczne z tekstu."""
    # Zamień słowa na operatory
    text = text.replace('razy', '*').replace('przez', '/').replace('plus', '+').replace('minus', '-')
    text = text.replace('×', '*').replace('÷', '/')
    text = text.replace('ile to', '').replace('ile wynosi', '').replace('oblicz', '').strip()

    try:
        # Wydziel wyrażenie matematyczne
        match = re.search(r'[\d\s\+\-\*\/\(\)\.\^]+', text)
        if match:
            expr = match.group().strip()
            if expr and any(c.isdigit() for c in expr):
                result = eval(expr, {"__builtins__": {}}, {"sqrt": math.sqrt, "pi": math.pi})
                return f"Wynik: **{expr} = {round(result, 6)}** 🔢"
    except:
        pass
    return None

def get_response(user_message, bot_name, conversation_history):
    """Główna funkcja generująca odpowiedź bota."""
    normalized = normalize(user_message)

    # 1. Sprawdź matematykę
    math_keywords = ['ile to', 'ile wynosi', 'oblicz', 'razy', 'podziel', 'dodaj', 'odejmij',
                     '+', '-', '*', '/', '×', '÷', 'procent', '%']
    if any(kw in normalized for kw in math_keywords) or re.search(r'\d+\s*[\+\-\*\/]\s*\d+', normalized):
        calc_result = calculate(normalized)
        if calc_result:
            return calc_result

    # 2. Sprawdź bazę wiedzy (dokładne dopasowanie)
    for key, value in KNOWLEDGE_BASE.items():
        if key in normalized:
            return value.replace("{bot_name}", bot_name)

    # 3. Sprawdź bazę wiedzy (częściowe dopasowanie słów kluczowych)
    words = normalized.split()
    best_match = None
    best_score = 0
    for key, value in KNOWLEDGE_BASE.items():
        key_words = key.split()
        score = sum(1 for w in key_words if w in words)
        if score > best_score and score >= len(key_words) * 0.6:
            best_score = score
            best_match = value
    if best_match:
        return best_match.replace("{bot_name}", bot_name)

    # 4. Fallback — domyślna odpowiedź
    fallbacks = [
        f"Hmm, nie jestem pewny jak odpowiedzieć na '{user_message}'. Spróbuj zapytać inaczej!",
        "To ciekawe pytanie! Niestety nie mam na nie odpowiedzi w swojej bazie wiedzy.",
        "Nie rozumiem tego pytania. Możesz je przeformułować? Mogę też wykonać obliczenia matematyczne!",
        f"Jako {bot_name} ciągle się uczę. To pytanie mnie zaskoczyło! 🤔",
    ]
    import random
    return random.choice(fallbacks)

# ============================================================
#  ROUTES (ŚCIEŻKI URL)
# ============================================================
@app.route('/')
def index():
    """Strona główna — wyświetla okno czatu."""
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    if 'conversation' not in session:
        session['conversation'] = []
    if 'bot_name' not in session:
        session['bot_name'] = 'Emi'
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Endpoint API przyjmujący wiadomości i zwracający odpowiedź bota."""
    data = request.json
    user_message = data.get('message', '').strip()
    bot_name = data.get('bot_name', session.get('bot_name', 'Emi'))

    if not user_message:
        return jsonify({'error': 'Pusta wiadomość'}), 400

    # Pobierz historię rozmowy z sesji
    if 'conversation' not in session:
        session['conversation'] = []

    conversation = session['conversation']

    # Dodaj wiadomość użytkownika do historii
    conversation.append({'role': 'user', 'content': user_message})

    # Generuj odpowiedź
    bot_response = get_response(user_message, bot_name, conversation)

    # Dodaj odpowiedź bota do historii
    conversation.append({'role': 'bot', 'content': bot_response})

    # Zachowaj max 50 wiadomości w historii
    if len(conversation) > 50:
        session['conversation'] = conversation[-50:]
    else:
        session['conversation'] = conversation
    session.modified = True

    return jsonify({
        'response': bot_response,
        'bot_name': bot_name,
        'message_count': len(conversation)
    })

@app.route('/settings', methods=['POST'])
def update_settings():
    """Zapisuje ustawienia (np. nazwę bota)."""
    data = request.json
    if 'bot_name' in data and data['bot_name'].strip():
        session['bot_name'] = data['bot_name'].strip()[:20]
        session.modified = True
    return jsonify({'status': 'ok', 'bot_name': session.get('bot_name', 'Emi')})

@app.route('/clear', methods=['POST'])
def clear_history():
    """Czyści historię rozmowy."""
    session['conversation'] = []
    session.modified = True
    return jsonify({'status': 'ok'})

@app.route('/history', methods=['GET'])
def get_history():
    """Zwraca historię rozmowy."""
    return jsonify({
        'conversation': session.get('conversation', []),
        'bot_name': session.get('bot_name', 'Emi')
    })

# ============================================================
#  URUCHOMIENIE
# ============================================================
if __name__ == '__main__':
    print("🤖 Chatbot startuje na http://localhost:5000")
    app.run(debug=True, port=5000)
