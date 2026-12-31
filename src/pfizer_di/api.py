"""Local-only FastAPI interface; no persistence or external model calls."""
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool
from .service import analyze, MAX_BYTES
from .ingest import IngestionError

app = FastAPI(title="Document Intelligence", version="0.10.0")

HTML = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Document Intelligence</title>
<style>body{font:16px system-ui;max-width:850px;margin:40px auto;padding:0 20px;color:#17243b}
input,button{font:inherit;padding:10px;margin:8px 0}input[type=text]{width:95%}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef2f7;padding:16px}
button{background:#173d65;color:white;border:0;border-radius:5px}</style>
<h1>Document Intelligence</h1><p>Independent research prototype. Public or synthetic PDFs only. No clinical use.</p>
<form id="form"><label>PDF (10 MB, 20 pages maximum)<br><input id="file" type="file" accept="application/pdf" required></label><br>
<label>Optional question<br><input id="question" type="text" maxlength="500"></label><br>
<button id="submit">Analyze document</button></form><p id="status" role="status"></p>
<h2>Results</h2><pre id="output"></pre>
<script>
const form=document.getElementById('form'), statusEl=document.getElementById('status'), out=document.getElementById('output'), btn=document.getElementById('submit');
form.addEventListener('submit',async e=>{e.preventDefault();btn.disabled=true;out.textContent='';statusEl.textContent='Analyzing…';
try{const file=document.getElementById('file').files[0];if(file.size>10000000)throw Error('File exceeds limit');
const q=document.getElementById('question').value;
const r=await fetch('/analyze?question='+encodeURIComponent(q),{method:'POST',headers:{'Content-Type':'application/pdf'},body:file});
const data=await r.json();out.textContent=JSON.stringify(data,null,2);statusEl.textContent=r.ok?'Analysis complete':'Request failed';
}catch(err){statusEl.textContent=String(err)}finally{btn.disabled=false}});
</script></html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/analyze")
async def analyze_pdf(request: Request, question: str = ""):
    if len(question) > 500:
        raise HTTPException(422, "Question exceeds 500 characters")
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/pdf":
        raise HTTPException(415, "Expected application/pdf")
    data = bytearray()
    async for block in request.stream():
        if len(data) + len(block) > MAX_BYTES:
            raise HTTPException(413, "PDF exceeds byte limit")
        data.extend(block)
    try:
        return await run_in_threadpool(analyze, bytes(data), question)
    except IngestionError as exc:
        raise HTTPException(422, str(exc)) from exc
