import os
import json
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import internet_search, web_scraper, read_local_file, save_to_csv, send_outreach_email

load_dotenv()

def get_llms(custom_api_key: str = None):
    key = custom_api_key or os.environ.get("GEMINI_API_KEY")
    
    # 1. Flash model - ya utafiti na kusoma mafaili (Kasi kubwa)
    flash_llm = LLM(
        model="gemini/gemini-flash-latest",
        temperature=0.4,
        api_key=key,
        max_rpm=2
    )
    
    # 2. Pro model - ya uandishi na kufanya maamuzi (Ubunifu wa juu)
    pro_llm = LLM(
        model="gemini/gemini-pro-latest",
        temperature=0.7,
        api_key=key,
        max_rpm=2
    )
    
    # 3. Meta-Agent LLM
    meta_llm = ChatGoogleGenerativeAI(
        model="gemini-flash-latest",
        temperature=0.2,
        google_api_key=key
    )
    
    return flash_llm, pro_llm, meta_llm

# 1. KADA YA KWANZA: Marketing & Content Creation
def run_marketing_crew(topic: str, custom_api_key: str = None, filepath: str = None):
    flash_llm, pro_llm, _ = get_llms(custom_api_key)
    
    tools = [internet_search]
    extra_prompt = ""
    if filepath:
        tools.append(read_local_file)
        extra_prompt = f" Pia soma faili lililopakiwa hapa: {filepath} ukitumia zana ya read_local_file kupata takwimu za ndani."

    researcher = Agent(
        role=os.environ.get("CUSTOM_RESEARCHER_ROLE") or "Mtafiti wa Masoko",
        goal=os.environ.get("CUSTOM_RESEARCHER_GOAL") or f"Tafuta mada na habari za hivi punde mtandaoni kuhusu: {topic}.{extra_prompt}",
        backstory=os.environ.get("CUSTOM_RESEARCHER_BACKSTORY") or "Wewe ni mtaalamu wa masoko. Unatafuta data na mada zinazovuma mtandaoni pamoja na kuchambua ripoti za ndani.",
        tools=tools,
        llm=flash_llm,
        verbose=True
    )
    writer = Agent(
        role=os.environ.get("CUSTOM_WRITER_ROLE") or "Mwandishi wa Maudhui",
        goal=os.environ.get("CUSTOM_WRITER_GOAL") or f"Andika makala ya kuvutia na posti ya mitandao ya kijamii kulingana na ripoti ya utafiti.",
        backstory=os.environ.get("CUSTOM_WRITER_BACKSTORY") or "Wewe ni mwandishi mahiri. Unageuza takwimu kuwa hadithi za kuvutia wateja.",
        llm=pro_llm,
        verbose=True
    )
    editor = Agent(
        role=os.environ.get("CUSTOM_EDITOR_ROLE") or "Mhariri Mkuu",
        goal=os.environ.get("CUSTOM_EDITOR_GOAL") or "Pitia kazi, sahihisha lugha, na hakikisha ina vigezo vyote vya SEO na ubora.",
        backstory=os.environ.get("CUSTOM_EDITOR_BACKSTORY") or "Wewe ni mhariri mwenye jicho la kipekee. Unahakikisha kazi inakuwa bora 100%.",
        llm=pro_llm,
        verbose=True
    )

    task1 = Task(
        description=f"Tafuta mada 3 muhimu na takwimu zinazohusiana na: {topic} ukitumia internet search. {extra_prompt}",
        expected_output="Ripoti ya kina ya utafiti na takwimu zake.",
        agent=researcher
    )
    task2 = Task(
        description="Andika makala ya blog (maneno 500), posti ya LinkedIn, posti ya Instagram (ikiwemo wazo la picha/image prompt na hashtags), posti ya Facebook (ya kirafiki na inayovutia maoni), na posti ya Threads (fupi na yenye vionjo). Kila posti iendane na sifa za mtandao huo.",
        expected_output="Blog post, LinkedIn post, Instagram post, Facebook post, na Threads post zikiwa katika rasimu.",
        agent=writer
    )
    task3 = Task(
        description="Hariri maudhui yote yaliyopita (Blog, LinkedIn, Instagram, Facebook, na Threads). Sahihisha sarufi na kuongeza mvuto wa biashara.",
        expected_output="Maudhui yote yaliyosafishwa kikamilifu katika muundo wa Markdown yakiwa yamegawanywa kwa mtandao husika.",
        agent=editor,
        output_file="marketing_result.md"
    )

    crew = Crew(agents=[researcher, writer, editor], tasks=[task1, task2, task3], verbose=True)
    return crew.kickoff()

# 2. KADA YA PILI: Market & Competitor Analysis
def run_competitor_crew(competitor_url: str, custom_api_key: str = None, filepath: str = None):
    flash_llm, pro_llm, _ = get_llms(custom_api_key)
    
    tools = [web_scraper, internet_search]
    extra_prompt = ""
    if filepath:
        tools.append(read_local_file)
        extra_prompt = f" Linganisha na data za faili lililopakiwa hapa: {filepath}."

    analyst = Agent(
        role="Mchambuzi wa Tovuti za Washindani",
        goal=f"Soma na uchambue maudhui yaliyopo kwenye tovuti hii: {competitor_url}.{extra_prompt}",
        backstory="Wewe ni mtaalamu wa kusoma kurasa za wavuti na kupata taarifa za bidhaa zao na kuzilinganisha na ripoti zetu za ndani.",
        tools=tools,
        llm=flash_llm,
        verbose=True
    )
    strategist = Agent(
        role="Mkakati wa SWOT na Ushindani",
        goal="Tengeneza uchambuzi wa SWOT na mbinu za kumshinda mshindani huyu.",
        backstory="Wewe ni mshauri mkuu wa biashara. Unajua jinsi ya kupata udhaifu wa washindani na kuutumia kupata ushindi.",
        llm=pro_llm,
        verbose=True
    )

    task1 = Task(
        description=f"Soma tovuti ya mshindani na upate maelezo ya kina ya bidhaa zao na ujumbe wao. {extra_prompt}",
        expected_output="Uchambuzi wa bidhaa na ujumbe wa mshindani.",
        agent=analyst
    )
    task2 = Task(
        description="Tengeneza uchambuzi wa SWOT (Strengths, Weaknesses, Opportunities, Threats) na upendekeze mbinu 3 za biashara yetu kuwashinda.",
        expected_output="Ripoti kamili ya SWOT na Mkakati wa Ushindani katika muundo wa Markdown.",
        agent=strategist,
        output_file="competitor_analysis_result.md"
    )

    crew = Crew(agents=[analyst, strategist], tasks=[task1, task2], verbose=True)
    return crew.kickoff()

# 3. KADA YA TATU: Lead Generation & Outreach
def run_lead_crew(industry: str, custom_api_key: str = None, filepath: str = None):
    flash_llm, pro_llm, _ = get_llms(custom_api_key)
    
    tools = [internet_search]
    extra_prompt = ""
    if filepath:
        tools.append(read_local_file)
        extra_prompt = f" Tumia orodha ya wateja waliopo kwenye faili hili kama kumbukumbu: {filepath}."

    finder = Agent(
        role="Mtafiti wa Wateja Watarajiwa (Leads)",
        goal=f"Tafuta kampuni 5 zinazoongoza katika sekta hii: {industry}.{extra_prompt} na uhifadhi data kwenye database ya CSV.",
        backstory="Wewe ni mtaalamu wa kutafuta wateja. Unapitia taarifa za soko na za ndani kupata kampuni zenye uhitaji mkubwa, na unazihifadhi kwenye database ya CSV.",
        tools=tools + [save_to_csv],
        llm=flash_llm,
        verbose=True
    )
    sales_rep = Agent(
        role="Mwandishi wa Barua Pepe na Mtekelezaji wa Outreach",
        goal="Andika barua pepe ya mauzo ya kuvutia kwa kila kampuni iliyotafutwa na kuituma/kuokoa rasimu.",
        backstory="Wewe ni bingwa wa mauzo. Unatengeneza barua pepe na kutumia SMTP tool kuzituma au kuzihifadhi kama rasimu.",
        tools=[send_outreach_email],
        llm=pro_llm,
        verbose=True
    )

    task1 = Task(
        description=(
            f"Tafuta kampuni 3 halisi kwenye sekta ya {industry} na uandike changamoto zao. "
            "Baada ya kuzipata, tumia zana ya `save_to_csv` kuzihifadhi zote kwenye leads_database.csv. "
            "Format ya leads_json inapaswa kuwa JSON array sahihi, mfano: "
            "'[{\"company\": \"Twiga Foods\", \"industry\": \"Fintech\", \"challenge\": \"logistics\", \"email\": \"info@twiga.com\"}]'"
        ),
        expected_output="Orodha ya kampuni na mrejesho wa kuhifadhiwa kwenye database ya CSV.",
        agent=finder
    )
    task2 = Task(
        description=(
            "Andika barua pepe ya mauzo iliyolenga kutatua changamoto ya kila kampuni iliyotajwa. "
            "Kwa kila kampuni, tumia zana ya `send_outreach_email` kutuma barua pepe (au kuokoa rasimu). "
            "Hakikisha unawasilisha ripoti kamili ya barua pepe zote zilizotumiwa/zilizohifadhiwa."
        ),
        expected_output="Kiolezo cha barua pepe za mauzo (Cold Emails) zilizobinafsishwa na ripoti ya utumaji.",
        agent=sales_rep,
        output_file="sales_outreach_result.md"
    )

    crew = Crew(agents=[finder, sales_rep], tasks=[task1, task2], verbose=True)
    return crew.kickoff()

# 4. KADA YA NNE: DYNAMIC META-AGENT (UNIVERSAL SYSTEM FOR ANYTHING)
def run_universal_crew(user_request: str, custom_api_key: str = None, filepath: str = None):
    flash_llm, pro_llm, meta_llm = get_llms(custom_api_key)
    
    extra_context = ""
    if filepath:
        extra_context = f" Mtumiaji amepakia faili linalohusiana na kazi hii hapa: {filepath}."
        
    prompt = (
        "Wewe ni Meta-Agent Mkuu wa Mifumo ya AI. Mtumiaji anataka kutatua tatizo lifuatalo: \n"
        f"'{user_request}'\n{extra_context}\n\n"
        "Tengeneza mawakala (agents) 2 au 3 wanaohitajika kutatua kazi hii, na majukumu (tasks) yao.\n"
        "Matokeo yako lazima yawe katika JSON FORMAT TU yenye muundo ufuatao bila maelezo ya ziada:\n"
        "{\n"
        "  \"agents\": [\n"
        "    {\n"
        "      \"name\": \"jina la wakala\",\n"
        "      \"role\": \"jukumu la wakala kwa Kiswahili\",\n"
        "      \"goal\": \"lengo kuu la wakala kwa Kiswahili\",\n"
        "      \"backstory\": \"historia na sifa za wakala kwa Kiswahili\"\n"
        "    }\n"
        "  ],\n"
        "  \"tasks\": [\n"
        "    {\n"
        "      \"description\": \"maelezo ya jukumu hili kwa Kiswahili kwa undani\",\n"
        "      \"expected_output\": \"matokeo yanayotarajiwa kwa Kiswahili\",\n"
        "      \"assigned_agent\": \"jina la wakala anayepewa kazi hii\"\n"
        "    }\n"
        "  ]\n"
        "}"
    )
    
    response = meta_llm.invoke(prompt)
    raw_content = response.content.strip()
    
    if raw_content.startswith("```json"):
        raw_content = raw_content[7:]
    if raw_content.endswith("```"):
        raw_content = raw_content[:-3]
    raw_content = raw_content.strip()
    
    config = json.loads(raw_content)
    
    agents_dict = {}
    crew_agents = []
    
    for agent_cfg in config["agents"]:
        tools = []
        role_lower = agent_cfg["role"].lower()
        
        # Mawakala wote wa utafiti wanapata internet search tool na scraper
        if any(w in role_lower for w in ["tafiti", "chunguza", "research", "analyst"]):
            tools = [internet_search, web_scraper]
            if filepath:
                tools.append(read_local_file)
            agent_llm = flash_llm
        else:
            # Kama ana kazi ya kutuma email au database
            if any(w in role_lower for w in ["mauzo", "outreach", "email", "sales"]):
                tools = [send_outreach_email]
            elif any(w in role_lower for w in ["data", "hifadhi", "database", "csv"]):
                tools = [save_to_csv]
            agent_llm = pro_llm
            
        agent_obj = Agent(
            role=agent_cfg["role"],
            goal=agent_cfg["goal"],
            backstory=agent_cfg["backstory"],
            tools=tools,
            llm=agent_llm,
            verbose=True
        )
        agents_dict[agent_cfg["name"].lower()] = agent_obj
        crew_agents.append(agent_obj)
        
    crew_tasks = []
    for task_cfg in config["tasks"]:
        assigned = task_cfg["assigned_agent"].lower()
        agent_assigned = agents_dict.get(assigned, crew_agents[0])
        
        desc = task_cfg["description"]
        if filepath and agent_assigned.llm == flash_llm:
            desc += f" Tumia zana ya read_local_file kusoma data kutoka kwenye faili lililopakiwa: {filepath}."
            
        task_obj = Task(
            description=desc,
            expected_output=task_cfg["expected_output"],
            agent=agent_assigned
        )
        crew_tasks.append(task_obj)
        
    crew_tasks[-1].output_file = "universal_result.md"
    
    crew = Crew(agents=crew_agents, tasks=crew_tasks, verbose=True)
    return crew.kickoff()
