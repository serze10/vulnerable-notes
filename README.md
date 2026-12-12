# Vulnerable Notes

A very small Django application for a Cyber Security Base project. It demonstrates five OWASP Top 10 2021 vulnerabilities and their fixes.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install django cryptography
python3 manage.py migrate
python3 manage.py runserver
```

Open http://127.0.0.1:8000/. If that port is already in use, run:

```bash
python3 manage.py runserver 127.0.0.1:8001
```

Then open http://127.0.0.1:8001/.

## Vulnerabilities and fixes

The vulnerable implementations are active by default. Each fix is included as commented code in `src/pages/views.py`. To demonstrate a fix, comment out that flaw's active code, uncomment its fix, save the file, and restart the server. Test the same action again; registration and login should still work.

- A01: a user can open another user's note by changing its ID.
- A02: note secrets are stored as plaintext.
- A03: note search builds an SQL query from user input.
- A07: the hardcoded `admin` / `admin` credentials allow login.
- A09: failed login attempts are not logged.

For the A02 fix, provide an encryption key through the environment before starting the server. Keep the generated key private and use the same key when decrypting notes:

```bash
export NOTE_ENCRYPTION_KEY="$(python3 -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')"
```