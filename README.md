# MasterAgentic System: Desktop & aaPanel Deployment Guide

Karibu kwenye mfumo wa kiwango cha juu wa **MasterAgentic System**. Nyaraka hizi zitakuongoza jinsi ya kuandaa Desktop Application ya kompyuta (`.exe`), na jinsi ya kudeploy mfumo huu mtandaoni (Production Server) kwa kutumia panel ya **aaPanel**.

---

## 💻 1. Jinsi ya kutengeneza Desktop Application (.exe)

Ili kumkabidhi mteja mfumo unaofanya kazi moja kwa moja kwenye kompyuta yake bila kufungua terminal au kuandika code:

### Hatua za Kufuata:
1. Fungua terminal kwenye folda la mradi na kimbiza:
   ```bash
   .venv\Scripts\python compile_desktop.py
   ```
   *(Script hii itasakinisha `PyInstaller` kiotomatiki kama haipo na kuanza kujenga executable).*
2. Mchakato ukikamilika, fungua folda la `dist/` lililotengenezwa ndani ya mradi wako.
3. Ndani yake utakuta faili la **`desktop_run.exe`**.
4. Mteja anachotakiwa kufanya ni ku-double click faili hili. Mfumo utajiwasha wenyewe na kufungua kivinjari cha Chrome/Edge kiotomatiki kwenye anwani `http://127.0.0.1:8080`!

---

## ☁️ 2. Jinsi ya kudeploy kwenye aaPanel (Production Deployment)

**aaPanel** ni panel bora ya kusimamia server za Linux (Ubuntu/Debian/CentOS). Fuata hatua hizi kuweka mfumo huu hewani:

### Hatua ya A: Maandalizi ya Server na aaPanel
1. Hakikisha umesakinisha **aaPanel** kwenye VPS yako na kuruhusu port `80`, `443`, na `8080` (au port yoyote utakayotumia) kwenye firewall ya VPS (k.m. AWS Security Group, DigitalOcean Firewall, au Hetzner).
2. Ingia kwenye aaPanel dashboard na nenda kwenye tab ya **App Store**.
3. Tafuta na usakinishe:
   * **Nginx** (kwa ajili ya Reverse Proxy na SSL).
   * **Python Project Manager** (zana ya aaPanel ya kuendesha miradi ya Python kiotomatiki).

### Hatua ya B: Kupakia Mradi (Upload Project Files)
1. Kwenye aaPanel, nenda kwenye tab ya **Files**.
2. Nenda kwenye folda la `/www/wwwroot/` na utengeneze folda jipya (k.m. `master-agent`).
3. Pakia (Upload) faili zote za mradi huu ndani ya folda hilo, **ukiondoa** folda la `.venv` (tutaliunda upya kwenye server).

### Hatua ya C: Kuweka Mradi kwenye Python Project Manager
1. Fungua **Python Project Manager** kutoka App Store.
2. Bonyeza **Add Project** na ujaze fomu kama ifuatavyo:
   * **Project Name:** `master-agent`
   * **Project Path:** `/www/wwwroot/master-agent`
   * **Startup File:** `app.py`
   * **Run Mode:** `gunicorn` au `gunicorn+uvicorn` (FastAPI)
   * **Python Version:** Chagua toleo la Python 3.10 au 3.11 (aaPanel itajipakulia yenyewe toleo hili).
   * **Framework:** `FastAPI` (au chagua Python normal project na uweke `uvicorn` startup).
   * **Port:** `8080` (Hakikisha hailingani na miradi mingine).
   * **Processes:** `2` au `4` (Kulingana na nguvu ya RAM ya VPS yako).
3. Bonyeza **Confirm**. aaPanel itatengeneza virtual environment kiotomatiki na kuweka service ya backend.

### Hatua ya D: Kusakinisha Dependencies (requirements.txt)
1. Ndani ya **Python Project Manager**, bonyeza kitufe cha **Modules** au **pip** pembeni ya mradi wako.
2. aaPanel itasoma faili la `requirements.txt` na kukuletea orodha.
3. Bonyeza **Install All** au kimbiza amri hii kwenye terminal ya server:
   ```bash
   /www/wwwroot/master-agent/master-agent_venv/bin/pip install -r requirements.txt
   ```

### Hatua ya E: Kuweka Nginx Reverse Proxy na SSL (HTTPS)
1. Nenda kwenye tab ya **Website** katika aaPanel na ubonyeze **Add Site**.
2. Weka domain yako (k.m. `wakala.biasharayako.com`).
3. Baada ya kutengeneza tovuti, bonyeza **Settings** pembeni ya domain hiyo:
   * **SSL:** Nenda kwenye tab ya SSL, chagua **Let's Encrypt**, bonyeza checkboxes zote na ugote **Apply** kupata cheti cha bure cha SSL cha HTTPS.
   * **Reverse Proxy:** Nenda kwenye tab ya **Reverse Proxy**, bonyeza **Add Reverse Proxy**:
     - **Proxy Name:** `fastapi`
     - **Target URL:** `http://127.0.0.1:8080` (Port uliyoiweka kwenye Python Manager).
     - Bonyeza **Confirm**.
4. Sasa, ukifungua `https://wakala.biasharayako.com` kwenye browser, itaelekeza kiotomatiki kwenye mradi wako ukiwa salama na SSL hewani!

### Hatua ya F: Kudhibiti Environment Variables (API Keys)
Ili kuweka Gemini API Key au SMTP credential kwenye server:
1. Fungua folda la mradi `/www/wwwroot/master-agent/` katika aaPanel Files.
2. Hariri au tengeneza faili la **`.env`** na uweke:
   ```env
   GEMINI_API_KEY=weka_api_key_yako_hapa
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   ```
3. Nenda kwenye Python Project Manager na ubonyeze **Restart** mradi ili kuchukua sifa mpya za env.

Hongera! Mfumo wako sasa uko salama hewani 100%! 🚀
