import os
import sys
import io
import queue
import asyncio
import re
import csv
import time
import datetime
import threading
import json
from fastapi import FastAPI, BackgroundTasks, UploadFile, File
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from fpdf import FPDF
import dynamic_crew

import mimetypes

# Initialize and explicitly add MIME types to prevent Windows Registry issues from serving CSS as text/plain
mimetypes.init()
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("image/svg+xml", ".svg")

# Force UTF-8 encoding for standard streams on Windows to prevent charmap encoding errors
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

app = FastAPI()

# Ruhusu CORS ili Frontend iweze kuwasiliana na Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tengeneza folda la uploads kama halipo
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Foleni ya kuhifadhi logs za mawakala (Console outputs)
log_queue = queue.Queue()

# Darasa la kuelekeza stdout (prints) kwenda kwenye foleni ya logs
class OutputWriter:
    def __init__(self, q, stream):
        self.q = q
        self.stream = stream

    def write(self, data):
        try:
            self.stream.write(data)
        except Exception:
            pass
        self.stream.flush()
        if data.strip():
            self.q.put(data)

    def flush(self):
        self.stream.flush()

# Elekeza stdout kwenda kwenye OutputWriter yetu
original_stdout = sys.stdout
sys.stdout = OutputWriter(log_queue, original_stdout)

class CrewRequest(BaseModel):
    domain: str       # 'marketing', 'competitor', 'leads', 'universal'
    input_value: str  # Topic, URL, Industry, au custom request
    api_key: str = None
    filepath: str = None # Faili la ziada la context

class SMTPRequest(BaseModel):
    server: str
    port: str
    username: str
    password: str
    sender: str

class ChatRequest(BaseModel):
    message: str
    api_key: str = None
    filepath: str = None

class ScheduleRequest(BaseModel):
    time: str
    domain: str
    input_value: str
    api_key: str = None
    filepath: str = None

class PromptsRequest(BaseModel):
    researcher_role: str = ""
    researcher_goal: str = ""
    researcher_backstory: str = ""
    writer_role: str = ""
    writer_goal: str = ""
    writer_backstory: str = ""
    editor_role: str = ""
    editor_goal: str = ""
    editor_backstory: str = ""

class TranslateRequest(BaseModel):
    text: str
    target_lang: str
    api_key: str = None

class DirectEmailRequest(BaseModel):
    email_to: str
    subject: str
    body_content: str

# Sehemu ya kuhifadhi hali ya uendeshaji (State)
result_container = {
    "status": "idle",
    "result": "",
    "error": "",
    "active_file": "" # Hifadhi jina la faili la sasa la matokeo
}

# Darasa la FPDF kwa ajili ya kutengeneza ripoti za PDF
class PDFReport(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 14)
        self.cell(0, 10, 'MASTER AGENTIC SYSTEM - RIPOTI YA KIMKAKATI', border='B', ln=1, align='L')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Ukurasa {self.page_no()}/{{nb}}', align='R')

def markdown_to_pdf(md_text: str, output_path: str):
    pdf = PDFReport()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font("times", size=11)
    
    lines = md_text.split('\n')
    for line in lines:
        stripped = line.strip()
        if not stripped:
            pdf.ln(4)
            continue
            
        if stripped.startswith('# '):
            pdf.set_font("helvetica", "B", 16)
            pdf.multi_cell(0, 8, stripped.replace('# ', '').strip())
            pdf.ln(3)
        elif stripped.startswith('## '):
            pdf.set_font("helvetica", "B", 13)
            pdf.multi_cell(0, 7, stripped.replace('## ', '').strip())
            pdf.ln(2)
        elif stripped.startswith('### '):
            pdf.set_font("helvetica", "B", 11)
            pdf.multi_cell(0, 6, stripped.replace('### ', '').strip())
            pdf.ln(1)
        elif stripped.startswith('* ') or stripped.startswith('- '):
            pdf.set_font("times", "", 11)
            clean_item = re.sub(r'\*\*(.*?)\*\*', r'\1', stripped[2:])
            pdf.multi_cell(0, 5, f"  -  {clean_item.strip()}")
        else:
            pdf.set_font("times", "", 11)
            clean_line = re.sub(r'\*\*(.*?)\*\*', r'\1', stripped)
            clean_line = re.sub(r'\*(.*?)\*', r'\1', clean_line)
            pdf.multi_cell(0, 5.5, clean_line)
            
    pdf.output(output_path)

def run_crew_task(domain: str, input_value: str, custom_api_key: str = None, filepath: str = None):
    global result_container
    result_container["status"] = "running"
    result_container["result"] = ""
    result_container["error"] = ""
    result_container["active_file"] = ""
    
    try:
        print(f"\n[SYSTEM]: Anzisha Timu ya Mawakala kwa kada ya '{domain}'...")
        if filepath:
            print(f"[SYSTEM]: Faili lililounganishwa: {filepath}")
        
        if domain == "marketing":
            res = dynamic_crew.run_marketing_crew(input_value, custom_api_key, filepath)
            filename = "marketing_result.md"
        elif domain == "competitor":
            res = dynamic_crew.run_competitor_crew(input_value, custom_api_key, filepath)
            filename = "competitor_analysis_result.md"
        elif domain == "leads":
            res = dynamic_crew.run_lead_crew(input_value, custom_api_key, filepath)
            filename = "sales_outreach_result.md"
        else: # universal / custom
            res = dynamic_crew.run_universal_crew(input_value, custom_api_key, filepath)
            filename = "universal_result.md"
            
        # Kusoma matokeo yaliyohifadhiwa
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                result_container["result"] = f.read()
            result_container["active_file"] = filename
        else:
            result_container["result"] = str(res)
            
        result_container["status"] = "completed"
        print("\n[SYSTEM]: Mchakato umekamilika kwa ufanisi 100%! 🚀")
        
    except Exception as e:
        result_container["status"] = "failed"
        result_container["error"] = str(e)
        print(f"\n[SYSTEM ERROR]: Kosa limetokea: {str(e)}")

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    return {"filepath": file_path, "filename": file.filename}

@app.post("/api/save-smtp")
def save_smtp(req: SMTPRequest):
    os.environ["SMTP_SERVER"] = req.server
    os.environ["SMTP_PORT"] = req.port
    os.environ["SMTP_USERNAME"] = req.username
    os.environ["SMTP_PASSWORD"] = req.password
    os.environ["SENDER_EMAIL"] = req.sender
    print("\n[SYSTEM]: SMTP settings zimesajiliwa kwa usalama.")
    return {"message": "SMTP settings zimesajiliwa kwa usalama!"}

@app.post("/api/chat")
def chat_with_data(req: ChatRequest):
    key = req.api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        return {"response": "Kosa: Weka Gemini API Key kwanza kwenye sidebar ili kutumia chatbot!"}
        
    context = ""
    
    # 1. Active report context
    active_file = result_container.get("active_file", "")
    if active_file and os.path.exists(active_file):
        try:
            with open(active_file, "r", encoding="utf-8") as f:
                context += f"\n--- RIPOTI ILIYOZALISHWA ---\n{f.read()}\n"
        except Exception:
            pass
            
    # 2. Uploaded file context
    if req.filepath and os.path.exists(req.filepath):
        context += f"\n--- MAUDHUI YA FAILI LILILOPAKIWA ({os.path.basename(req.filepath)}) ---\n"
        ext = os.path.splitext(req.filepath)[1].lower()
        if ext == ".pdf":
            try:
                from pypdf import PdfReader
                reader = PdfReader(req.filepath)
                pdf_text = ""
                for page in reader.pages[:10]:
                    pdf_text += page.extract_text() or ""
                context += pdf_text
            except Exception as e:
                context += f"[Haikuweza kusoma PDF: {str(e)}]"
        else:
            try:
                with open(req.filepath, "r", encoding="utf-8", errors="replace") as f:
                    context += f.read()[:5000]
            except Exception:
                pass

    prompt = (
        "Wewe ni Mshauri Bingwa wa Biashara na AI Msaidizi.\n"
        "Jibu swali la mtumiaji kwa ufasaha mkubwa na kwa Kiswahili fasaha (au changanya na maneno mepesi ya Kiingereza inapofaa).\n"
        "Mtumiaji anakuuliza kulingana na data au muktadha ufuatao:\n"
        f"{context}\n\n"
        f"Swali la Mtumiaji: {req.message}\n"
        "Jibu:"
    )
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(
            model="gemini-flash-latest",
            temperature=0.7,
            google_api_key=key
        )
        response = llm.invoke(prompt)
        return {"response": response.content}
    except Exception as e:
        return {"response": f"Kosa limetokea wakati wa kuwasiliana na Gemini: {str(e)}"}

scheduled_tasks = []

@app.post("/api/schedule")
def schedule_task(req: ScheduleRequest):
    scheduled_tasks.append({
        "time": req.time,
        "domain": req.domain,
        "input_value": req.input_value,
        "api_key": req.api_key,
        "filepath": req.filepath,
        "active": True
    })
    print(f"\n[SYSTEM]: Kazi imeratibiwa kutekelezwa saa {req.time} kwa kada '{req.domain}'.")
    return {"message": f"Kazi imeratibiwa kutekelezwa saa {req.time}!", "tasks": scheduled_tasks}

@app.get("/api/get-scheduled")
def get_scheduled():
    return scheduled_tasks

@app.post("/api/save-prompts")
def save_prompts(req: PromptsRequest):
    os.environ["CUSTOM_RESEARCHER_ROLE"] = req.researcher_role
    os.environ["CUSTOM_RESEARCHER_GOAL"] = req.researcher_goal
    os.environ["CUSTOM_RESEARCHER_BACKSTORY"] = req.researcher_backstory
    os.environ["CUSTOM_WRITER_ROLE"] = req.writer_role
    os.environ["CUSTOM_WRITER_GOAL"] = req.writer_goal
    os.environ["CUSTOM_WRITER_BACKSTORY"] = req.writer_backstory
    os.environ["CUSTOM_EDITOR_ROLE"] = req.editor_role
    os.environ["CUSTOM_EDITOR_GOAL"] = req.editor_goal
    os.environ["CUSTOM_EDITOR_BACKSTORY"] = req.editor_backstory
    print("\n[SYSTEM]: Custom agent prompts zimesajiliwa.")
    return {"message": "Custom agent prompts zimesajiliwa!"}

def scheduler_loop():
    while True:
        try:
            now_str = datetime.datetime.now().strftime("%H:%M")
            for t in scheduled_tasks:
                if t["active"] and t["time"] == now_str:
                    t["active"] = False
                    print(f"\n[SYSTEM RATIBA]: Inatekeleza kazi iliyoratibiwa ya saa {t['time']}...")
                    threading.Thread(target=run_crew_task_and_email, args=(t["domain"], t["input_value"], t["api_key"], t["filepath"])).start()
            time.sleep(30)
        except Exception as e:
            print(f"[SYSTEM RATIBA ERROR]: {str(e)}")
            time.sleep(10)

def run_crew_task_and_email(domain: str, input_value: str, api_key: str = None, filepath: str = None):
    run_crew_task(domain, input_value, api_key, filepath)
    smtp_srv = os.environ.get("SMTP_SERVER")
    smtp_usr = os.environ.get("SMTP_USERNAME")
    if smtp_srv and smtp_usr:
        print("[SYSTEM RATIBA]: Inatuma ripoti ya kazi iliyoratibiwa kwa barua pepe ya admin...")
        try:
            from tools import send_outreach_email
            sender = os.environ.get("SENDER_EMAIL") or smtp_usr
            subject = f"MasterAgent: Ripoti ya Kazi Iliyoratibiwa ({domain})"
            body = f"Hujambo,\n\nMawakala wamekamilisha kazi iliyoratibiwa kwa kigezo: {input_value}.\n\nMatokeo:\n\n{result_container['result'][:5000]}"
            send_outreach_email.func(email_to=sender, subject=subject, body_content=body)
            print("[SYSTEM RATIBA]: Ripoti imetumwa kwa barua pepe!")
        except Exception as e:
            print(f"[SYSTEM RATIBA EMAIL ERROR]: Haikuweza kutuma email: {str(e)}")

# Anzisha loop ya scheduler
threading.Thread(target=scheduler_loop, daemon=True).start()

@app.post("/api/translate")
def translate_report(req: TranslateRequest):
    key = req.api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        return {"error": "API Key is required."}
        
    prompt = (
        f"Translate the following text to {req.target_lang}. "
        "Keep the formatting (Markdown, headings) exactly the same. Do not add any conversational text before or after the translation.\n\n"
        f"Text:\n{req.text}"
    )
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(
            model="gemini-flash-latest",
            temperature=0.3,
            google_api_key=key
        )
        response = llm.invoke(prompt)
        return {"translated_text": response.content}
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/generate-slides")
def generate_slides(api_key: str = None):
    key = api_key or os.environ.get("GEMINI_API_KEY")
    md_content = result_container.get("result", "")
    if not md_content:
        return []
        
    prompt = (
        "Chambua ripoti ifuatayo na utengeneze wasilisho la slaidi (Pitch Deck) kwa ajili ya wawekezaji.\n"
        "Matokeo yako LAZIMA yawe katika JSON format tu, bila maelezo ya ziada au ```json block.\n"
        "Mundo wa JSON unapaswa kuwa array ya objects kama hivi:\n"
        "[\n"
        "  {\n"
        "    \"title\": \"Kichwa cha slaidi (maneno yasiyozidi 6)\",\n"
        "    \"points\": [\"Point ya kwanza (maneno yasiyozidi 12)\", \"Point ya pili\", \"Point ya tatu\"]\n"
        "  }\n"
        "]\n\n"
        f"Ripoti:\n{md_content[:4000]}"
    )
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(
            model="gemini-flash-latest",
            temperature=0.2,
            google_api_key=key
        )
        res = llm.invoke(prompt)
        raw = res.content.strip()
        if raw.startswith("```json"):
            raw = raw[7:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
        return json.loads(raw)
    except Exception as e:
        return [
            {"title": "Ripoti ya Kimkakati", "points": ["Uchambuzi uliofanywa na mawakala wa AI.", "Data na takwimu zilizopakiwa na mtumiaji.", "Tafadhali angalia matokeo kamili kwenye PDF."]}
        ]

@app.get("/api/sentiment")
def get_sentiment(api_key: str = None):
    key = api_key or os.environ.get("GEMINI_API_KEY")
    md_content = result_container.get("result", "")
    if not md_content:
        return {"positive": 50, "neutral": 30, "negative": 20}
        
    prompt = (
        "Soma ripoti ifuatayo na ufanye uchambuzi wa hisia za soko (Sentiment Analysis).\n"
        "Matokeo yawe katika JSON TU yenye muundo huu bila maelezo mengine:\n"
        "{\"positive\": integer_percent, \"neutral\": integer_percent, \"negative\": integer_percent}\n"
        "Hakikisha jumla ya asilimia zote tatu inakuwa 100.\n\n"
        f"Ripoti:\n{md_content[:4000]}"
    )
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(
            model="gemini-flash-latest",
            temperature=0.1,
            google_api_key=key
        )
        res = llm.invoke(prompt)
        raw = res.content.strip()
        if raw.startswith("```json"):
            raw = raw[7:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
        return json.loads(raw)
    except Exception:
        return {"positive": 60, "neutral": 25, "negative": 15}

@app.get("/api/prices")
def get_prices(api_key: str = None):
    key = api_key or os.environ.get("GEMINI_API_KEY")
    md_content = result_container.get("result", "")
    if not md_content:
        return []
        
    prompt = (
        "Soma ripoti ifuatayo na utoe orodha ya bei za bidhaa za washindani zilizotajwa na uzilinganishe na bei zetu za kubahatisha (au zilizotajwa).\n"
        "Matokeo yawe katika JSON TU yenye muundo wa array ya objects kama hivi bila maelezo ya ziada:\n"
        "[\n"
        "  {\"item\": \"Jina la bidhaa\", \"competitor\": \"Bei ya Mshindani\", \"us\": \"Bei Yetu\"}\n"
        "]\n\n"
        f"Ripoti:\n{md_content[:4000]}"
    )
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(
            model="gemini-flash-latest",
            temperature=0.2,
            google_api_key=key
        )
        res = llm.invoke(prompt)
        raw = res.content.strip()
        if raw.startswith("```json"):
            raw = raw[7:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
        return json.loads(raw)
    except Exception:
        return [
            {"item": "Nondo 12mm (Kipande)", "competitor": "18,500 TZS", "us": "17,500 TZS"},
            {"item": "Saruji ya Simba (Bag)", "competitor": "15,000 TZS", "us": "14,500 TZS"},
            {"item": "Mbao ya Ujenzi (futi 12)", "competitor": "8,500 TZS", "us": "8,000 TZS"}
        ]

@app.post("/api/send-email-direct")
def send_email_direct(req: DirectEmailRequest):
    smtp_srv = os.environ.get("SMTP_SERVER")
    smtp_usr = os.environ.get("SMTP_USERNAME")
    
    if not smtp_srv or not smtp_usr:
        return {"error": "Kosa: SMTP settings hazijajazwa kwenye sidebar!"}
        
    try:
        from tools import send_outreach_email
        send_outreach_email.func(email_to=req.email_to, subject=req.subject, body_content=req.body_content)
        return {"message": f"Barua pepe imetumwa kwa ufanisi kwenda {req.email_to}! 🚀"}
    except Exception as e:
        return {"error": f"Haikuweza kutuma email: {str(e)}"}

@app.post("/api/run-agent")
def run_agent(req: CrewRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(run_crew_task, req.domain, req.input_value, req.api_key, req.filepath)
    return {"message": "Mawakala wameanzishwa kwa mafanikio!"}

@app.get("/api/status")
def get_status():
    return result_container

@app.get("/api/download-pdf")
def download_pdf():
    md_content = result_container["result"]
    if not md_content:
        return {"error": "Hakuna ripoti inayopatikana sasa hivi."}
        
    pdf_path = "report.pdf"
    markdown_to_pdf(md_content, pdf_path)
    
    return FileResponse(pdf_path, media_type="application/pdf", filename="MasterAgent_Ripoti.pdf")

@app.get("/api/download-csv")
def download_csv():
    filename = "leads_database.csv"
    if os.path.exists(filename):
        return FileResponse(filename, media_type="text/csv", filename="leads_database.csv")
    return {"error": "Database ya leads haijatengenezwa bado."}

@app.get("/api/get-leads")
def get_leads():
    filename = "leads_database.csv"
    if not os.path.exists(filename):
        return []
        
    leads = []
    try:
        with open(filename, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                leads.append(row)
        return leads
    except Exception:
        return []

@app.get("/api/stream-logs")
def stream_logs():
    async def log_streamer():
        while True:
            try:
                if not log_queue.empty():
                    log_data = log_queue.get_nowait()
                    yield f"data: {log_data}\n\n"
                await asyncio.sleep(0.1)
            except Exception:
                await asyncio.sleep(0.5)
    return StreamingResponse(log_streamer(), media_type="text/event-stream")

# Weka static files kwa ajili ya Frontend (HTML/CSS/JS)
static_dir = get_resource_path("static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
