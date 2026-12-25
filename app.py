import os, sqlite3, secrets, time
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY') or secrets.token_hex(32)
app.config.update(MAX_CONTENT_LENGTH=65536, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=bool(os.getenv('RENDER')))
DB = os.getenv('DATABASE_PATH', 'creare.db')
def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, owner TEXT, chat TEXT, role TEXT, content TEXT)')
    return c
@app.before_request
def identify():
    if 'owner' not in session: session['owner'] = secrets.token_hex(16)
@app.get('/')
def index(): return render_template('index.html')
@app.get('/api/history')
def history():
    with db() as c:
        rows = c.execute('SELECT chat, role, content FROM messages WHERE owner=? ORDER BY id', (session['owner'],)).fetchall()
    return jsonify([dict(r) for r in rows])
@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict): return jsonify(error='Invalid request'),400
    message, chat_id = data.get('message'), data.get('chat')
    if not isinstance(message,str) or not message.strip() or len(message)>8000 or not isinstance(chat_id,str) or not 1<=len(chat_id)<=80: return jsonify(error='Invalid message'),400
    if time.time()-session.get('last',0)<3: return jsonify(error='Please wait a few seconds.'),429
    session['last']=time.time()
    key=os.getenv('GEMINI_API_KEY')
    if not key: return jsonify(error='Set GEMINI_API_KEY in the server environment.'),503
    with db() as c:
        rows=c.execute('SELECT role, content FROM messages WHERE owner=? AND chat=? ORDER BY id DESC LIMIT 20',(session['owner'],chat_id)).fetchall()
    contents=[{'role':r['role'],'parts':[{'text':r['content']}]} for r in reversed(rows)]
    contents.append({'role':'user','parts':[{'text':message.strip()}]})
    try:
        from google import genai
        from google.genai import types
        client=genai.Client(api_key=key,http_options=types.HttpOptions(api_version='v1beta'))
        response=client.models.generate_content(model=os.getenv('GEMINI_MODEL','gemini-flash-latest'),contents=contents,config=types.GenerateContentConfig(system_instruction='You are Creare, a helpful study and general knowledge assistant.',max_output_tokens=2048))
        reply=response.text
        if not reply: return jsonify(error='No text returned. Try another prompt.'),502
    except Exception:
        app.logger.exception('Gemini request failed')
        return jsonify(error='Gemini request failed. Check server logs, model access and API quota.'),502
    with db() as c:
        c.executemany('INSERT INTO messages(owner,chat,role,content) VALUES (?,?,?,?)',[(session['owner'],chat_id,'user',message.strip()),(session['owner'],chat_id,'model',reply)])
    return jsonify(reply=reply)
@app.delete('/api/history/<chat_id>')
def delete(chat_id):
    with db() as c: c.execute('DELETE FROM messages WHERE owner=? AND chat=?',(session['owner'],chat_id))
    return jsonify(ok=True)
if __name__=='__main__': app.run(port=5000)
