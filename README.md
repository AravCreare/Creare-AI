# Creare
A Flask and Gemini chatbot with SQLite conversation history, responsive UI and theme switching. Messages are displayed as plain text for safety.

## Windows setup (PowerShell)
Install Python 3.12 and Git. Open this folder in VS Code.
```
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```
Create an API key at https://aistudio.google.com/apikey if eligible under Google's terms. Put the key and generated secret in .env. Select a model available to your account if the default alias fails. Never commit .env.
```
.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000.

## GitHub
Create an empty repository named creare at https://github.com/new.
```
git init
git add .
git commit -m "Build Creare chatbot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/creare.git
git push -u origin main
```
Check the Actions tab for CI results.

## Render
At https://dashboard.render.com create a Web Service, connect the repository, select Python and main. Build: `pip install -r requirements.txt`. Start: `gunicorn --workers 1 --threads 4 --timeout 120 app:app`. Add GEMINI_API_KEY, GEMINI_MODEL and a strong SECRET_KEY in Environment. Select a suitable plan and deploy. Enable auto-deploy after CI checks pass if available. Free instances sleep and SQLite data can disappear on restart. Do not expose a paid API key through an unrestricted public demo; add authentication and robust rate limits before public use. The included session cooldown is only a basic demo safeguard.

## Workflow
Browser -> Flask -> Gemini API -> Flask -> Browser; Flask stores successful messages in SQLite. GitHub Actions runs tests; Render deploys the repository. No API key is sent to the browser. Chat messages are sent to Google for processing. History is scoped to a signed browser session, not a user account.

## Submission
Capture your actual running website, GitHub repository, passing Actions run and Render deployment. Include these in your report with architecture, objectives, implementation, testing and conclusion. Confirm certificate requirements with your teacher.
