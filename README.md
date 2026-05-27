# AI Language Translator

This is a college project I built using Python and Flask. The idea is simple — you type some text, pick a language, and it translates it for you. Everything runs locally on your machine, no paid APIs needed.

---

## What it does

- Translate text between languages like English, French, Hindi, Bengali, Arabic, etc.
- Detects the language automatically if you don't know what it is
- You need to create an account to use it (login/register)
- Keeps a history of all your translations
- Has a simple web interface you can open in any browser

---

## Tools and Libraries Used

- **Flask** — Python web framework
- **argostranslate** — does the actual translation offline
- **NLTK** — cleans up the text before translating
- **langdetect** — figures out what language the text is in
- **MySQL** — stores users and translation history
- **JWT** — handles login sessions
- **Bootstrap 5** — makes the UI look decent

---

## How to Run It

First make sure you have Python and XAMPP installed.

**Step 1 — Install the required packages**
```
pip install -r requirements.txt
```

**Step 2 — Download NLTK data**
```
python -m nltk.downloader punkt
```

**Step 3 — Download language models (only needed once)**
```
python install_languages.py
```
This might take a few minutes. The models get saved to your AppData folder, not the project folder.

**Step 4 — Set up the database**

Open XAMPP, start MySQL, then open a MySQL shell and run:
```sql
CREATE DATABASE translator_db;
```

**Step 5 — Create a .env file**

Copy `.env.example` and rename it to `.env`. Fill in your details:
```
SECRET_KEY=anyrandomstring
DB_HOST=localhost
DB_PORT=3306
DB_NAME=translator_db
DB_USER=root
DB_PASSWORD=
DEBUG=True
```

**Step 6 — Start the server**
```
python run.py
```

Then open your browser and go to **http://127.0.0.1:5000**

---

## Project Structure

```
ai-translator-project/
├── run.py
├── install_languages.py
├── requirements.txt
├── .env
├── app/
│   ├── models/         — database tables
│   ├── helpers/        — auth and NLP helper functions
│   ├── translator/     — translation logic
│   ├── routes/         — API endpoints
│   ├── templates/      — HTML page
│   └── static/         — JavaScript file
└── tests/              — test files
```

---

## Running the Tests

```
pytest tests/ -v
```

---

## Notes

- Tested on Python 3.13 and XAMPP MySQL
- The database tables are created automatically when you first run the app
- Tokens expire after 30 minutes so you'll need to log in again after that
