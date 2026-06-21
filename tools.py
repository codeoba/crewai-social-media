import os
import csv
import smtplib
import urllib.request
import re
from email.mime.text import MIMEText
from bs4 import BeautifulSoup
from crewai.tools import tool
from duckduckgo_search import DDGS
import pypdf

@tool("internet_search")
def internet_search(query: str) -> str:
    """Tafuta habari za sasa hivi mtandaoni kuhusu mada yoyote."""
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=5)]
            if not results:
                return f"Hakuna matokeo yaliyopatikana kwa utafutaji: {query}"
            
            output = []
            for r in results:
                output.append(f"Kichwa: {r.get('title')}\nKiungo: {r.get('href')}\nMuhtasari: {r.get('body')}\n---")
            return "\n\n".join(output)
    except Exception as e:
        return f"Hitilafu imetokea wakati wa kutafuta: {str(e)}"

@tool("web_scraper")
def web_scraper(url: str) -> str:
    """Soma na uchambue maudhui yote yaliyo kwenye tovuti maalum kwa kutumia URL yake."""
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read()
            
        soup = BeautifulSoup(html, 'html.parser')
        
        # Ondoa scripts na style tags
        for script in soup(["script", "style"]):
            script.extract()
            
        text = soup.get_text()
        
        # Safisha nafasi zilizo wazi
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text[:8000]
    except Exception as e:
        return f"Imeshindikana kusoma tovuti hiyo: {str(e)}"

@tool("read_local_file")
def read_local_file(filepath: str) -> str:
    """Soma na uchambue maudhui yote yaliyopo kwenye faili la ndani lililopakiwa na mtumiaji (kama PDF au TXT)."""
    try:
        if not os.path.exists(filepath):
            return f"Faili halikupatikana kwenye njia hii: {filepath}"
            
        if filepath.lower().endswith('.pdf'):
            text = []
            reader = pypdf.PdfReader(filepath)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    text.append(t)
            return "\n\n".join(text)[:15000]
        else:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()[:15000]
    except Exception as e:
        return f"Imeshindikana kusoma faili hilo: {str(e)}"

@tool("save_to_csv")
def save_to_csv(leads_json: str) -> str:
    """Hifadhi orodha ya wateja watarajiwa (leads) kwenye faili la CSV (Database).
    Hakikisha unapitisha JSON string yenye muundo: '[{"company": "jina", "industry": "sekta", "challenge": "changamoto", "email": "email"}]'
    """
    try:
        leads = json_parse_robust(leads_json)
        if not leads:
            return "Hitilafu: Data ya leads iliyowasilishwa sio JSON sahihi."
            
        filename = "leads_database.csv"
        file_exists = os.path.exists(filename)
        
        headers = ["company", "industry", "challenge", "email"]
        
        with open(filename, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            if not file_exists:
                writer.writeheader()
            for lead in leads:
                # Safisha na uhakikishe keys zipo
                clean_lead = {h: lead.get(h, "N/A") for h in headers}
                writer.writerow(clean_lead)
                
        return f"Leads {len(leads)} zimehifadhiwa kikamilifu kwenye leads_database.csv"
    except Exception as e:
        return f"Imeshindikana kuhifadhi kwenye CSV: {str(e)}"

@tool("send_outreach_email")
def send_outreach_email(to_email: str, subject: str, body: str) -> str:
    """Tuma barua pepe ya mauzo ya kujaribu (Outreach Cold Email) kwa mteja mtarajiwa.
    Kama SMTP haijasanidiwa, itahifadhi barua pepe hiyo kama rasimu (Draft) ya uokoaji kwenye faili la ndani.
    """
    smtp_server = os.environ.get("SMTP_SERVER")
    smtp_port = os.environ.get("SMTP_PORT", "587")
    smtp_user = os.environ.get("SMTP_USERNAME")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    sender_email = os.environ.get("SENDER_EMAIL")
    
    # Kama SMTP settings hazipo, hifadhi kama Draft
    if not all([smtp_server, smtp_user, smtp_password, sender_email]):
        draft_file = "email_outbox_drafts.txt"
        try:
            with open(draft_file, mode='a', encoding='utf-8') as f:
                f.write(f"=== EMAIL DRAFT TO: {to_email} ===\n")
                f.write(f"Subject: {subject}\n")
                f.write(f"Body:\n{body}\n")
                f.write("="*50 + "\n\n")
            return f"[DRAFT SAVED]: Kwa sababu SMTP haijasanidiwa bado, barua pepe kwa '{to_email}' imehifadhiwa kama Rasimu kwenye 'email_outbox_drafts.txt'."
        except Exception as e:
            return f"Hitilafu wakati wa kuokoa rasimu: {str(e)}"
            
    # Tuma email halisi
    try:
        msg = MIMEText(body, 'plain', 'utf-8')
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = to_email
        
        with smtplib.SMTP(smtp_server, int(smtp_port)) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.sendmail(sender_email, [to_email], msg.as_string())
            
        return f"[EMAIL SENT]: Barua pepe kwa '{to_email}' imetumwa kikamilifu!"
    except Exception as e:
        return f"Imeshindikana kutuma barua pepe kwa '{to_email}': {str(e)}"

def json_parse_robust(raw_json: str):
    """Msaada wa kusafisha na kuparse JSON string robustly."""
    import json
    try:
        return json.loads(raw_json)
    except Exception:
        # Jaribu kusafisha string kama ina alama za markdown
        try:
            clean = raw_json.strip()
            if clean.startswith("```json"):
                clean = clean[7:]
            if clean.endswith("```"):
                clean = clean[:-3]
            clean = clean.strip()
            return json.loads(clean)
        except Exception:
            return None
