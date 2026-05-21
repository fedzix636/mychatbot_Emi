# 🤖 MyChatbot — Instrukcja uruchomienia

## Struktura projektu

```
mychatbot/
│
├── app.py                  ← Serce projektu: serwer + logika bota (Python)
├── requirements.txt        ← Lista bibliotek do zainstalowania
├── Procfile                ← Plik dla hostingu (Render)
│
├── templates/
│   └── index.html          ← Strona internetowa (HTML)
│
└── static/
    ├── css/
    │   └── style.css       ← Wygląd strony (ciemny motyw, animacje)
    └── js/
        └── chat.js         ← Interakcje w przeglądarce (JavaScript)
```

---

## KROK 1 — Zainstaluj Python

Sprawdź czy masz Pythona:
```bash
python --version
```
Jeśli nie masz: pobierz z https://www.python.org/downloads/
Zaznacz "Add Python to PATH" podczas instalacji!

---

## KROK 2 — Otwórz terminal w folderze projektu

- **Windows**: Kliknij prawym przyciskiem w folderze → "Otwórz terminal" (lub PowerShell)
- **Mac/Linux**: Otwórz Terminal, wpisz: `cd ścieżka/do/mychatbot`

---

## KROK 3 — Stwórz środowisko wirtualne (opcjonalne, ale zalecane)

```bash
python -m venv venv
```

Aktywuj je:
- **Windows**: `venv\Scripts\activate`
- **Mac/Linux**: `source venv/bin/activate`

---

## KROK 4 — Zainstaluj Flask

```bash
pip install -r requirements.txt
```

Poczekaj chwilę — zainstaluje Flask automatycznie.

---

## KROK 5 — Uruchom serwer

```bash
python app.py
```

Powinieneś zobaczyć:
```
🤖 Chatbot startuje na http://localhost:5000
 * Running on http://127.0.0.1:5000
```

---

## KROK 6 — Otwórz w przeglądarce

Wejdź na: **http://localhost:5000**

Twój chatbot działa! 🎉

---

## Jak zatrzymać serwer

Naciśnij `Ctrl + C` w terminalu.

---

## Jak dodać nowe odpowiedzi bota

Otwórz plik `app.py` i znajdź słownik `KNOWLEDGE_BASE`.
Dodaj nowe wpisy na końcu (przed ostatnim `}`):

```python
"twoje pytanie": "odpowiedź bota",
"co to jest html": "HTML to język stron internetowych!",
```

Pamiętaj: małe litery, bez znaków specjalnych w kluczu.

---

## PUBLIKACJA W INTERNECIE — Render.com (DARMOWE)

1. Stwórz konto na https://render.com
2. Wgraj projekt na GitHub (darmowe konto)
3. W Render: "New" → "Web Service" → połącz repo
4. Ustawienia:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Kliknij "Deploy" — za kilka minut strona będzie online!

---

## Jak podłączyć prawdziwe AI (Claude API)

1. Zdobądź klucz API na: https://console.anthropic.com
2. Zainstaluj bibliotekę: `pip install anthropic`
3. W `app.py` zastąp funkcję `get_response()`:

```python
import anthropic

client = anthropic.Anthropic(api_key="TWÓJ_KLUCZ_TUTAJ")

def get_response(user_message, bot_name, conversation_history):
    # Zbuduj historię dla API
    messages = [{"role": m["role"] if m["role"] != "bot" else "assistant",
                 "content": m["content"]} for m in conversation_history[-10:]]
    
    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1024,
        system=f"Jesteś pomocnym asystentem o imieniu {bot_name}. Odpowiadaj po polsku.",
        messages=messages
    )
    return response.content[0].text
```

---

## Możliwe błędy i rozwiązania

**"ModuleNotFoundError: No module named 'flask'"**
→ Uruchom: `pip install flask`

**"Address already in use" (port 5000 zajęty)**
→ W `app.py` zmień port: `app.run(debug=True, port=5001)`

**Strona nie ładuje się po http://localhost:5000**
→ Upewnij się, że serwer działa (terminal pokazuje "Running on...")

**Zmiany w kodzie nie działają**
→ Restart serwera: Ctrl+C, potem znów `python app.py`
