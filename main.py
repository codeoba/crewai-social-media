import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

# 1. Pakia funguo za API kutoka kwenye faili la .env
load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key or api_key == "WEKA_API_KEY_YAKO_HAPA":
    print("[WARNING]: Tafadhali weka GEMINI_API_KEY yako sahihi kwenye faili la .env")

# 2. Sanidi Model ya AI (Gemini 2.5 Flash)
gemini_llm = LLM(
    model="gemini/gemini-2.5-flash",
    temperature=0.7,
    api_key=api_key
)

# 3. Tengeneza Mawakala (Agents)
# Kila wakala anahitaji: Role, Goal, Backstory, na LLM config

# Wakala wa 1: Mtafiti wa Mada (Trend Researcher)
researcher = Agent(
    role="Mtafiti wa Teknolojia na AI",
    goal="Tafuta na uchambue mada za hivi punde na zinazovuma (trends) kuhusu Artificial Intelligence na matumizi yake katika biashara.",
    backstory="Wewe ni mtaalamu wa kufuatilia habari za teknolojia. Kazi yako ni kupata mada zenye mvuto mkubwa na zenye manufaa kwa wajasiriamali na wataalamu wa IT.",
    llm=gemini_llm,
    verbose=True
)

# Wakala wa 2: Mwandishi wa Maudhui (Content Writer)
writer = Agent(
    role="Mwandishi wa Maudhui ya Mitandao ya Kijamii",
    goal="Andika posti ya kuvutia ya mtandao wa LinkedIn na Twitter kulingana na ripoti ya mtafiti.",
    backstory="Wewe ni mwandishi mahiri wa maudhui ya biashara na teknolojia. Unajua jinsi ya kuandika kwa lugha rahisi, yenye kuelimisha na kuvutia wasomaji watoe maoni yao.",
    llm=gemini_llm,
    verbose=True
)

# Wakala wa 3: Mhariri na Mtaalamu wa SEO (SEO & Formatting Editor)
editor = Agent(
    role="Mhariri na Mtaalamu wa Uboreshaji (SEO)",
    goal="Pitia posti iliyoandikwa, rekebisha mpangilio (formatting), ongeza hashtags zinazovutia, na uhakikishe ina wito wa kuchukua hatua (Call to Action - CTA).",
    backstory="Wewe ni mhariri mwenye jicho la kipekee la kuona makosa ya kisarufi na kuboresha mvuto wa makala. Unahakikisha posti inavutia watu wengi kusoma na kusambaza.",
    llm=gemini_llm,
    verbose=True
)


# 4. Tengeneza Majukumu (Tasks)
# Kila jukumu linahitaji: Description, Expected Output, na Agent anayehusika

task_research = Task(
    description=(
        "Chunguza mada 3 muhimu zinazovuma wiki hii kuhusu AI katika kurahisisha biashara. "
        "Andika muhtasari mfupi wa kila mada na kwa nini ni muhimu."
    ),
    expected_output="Ripoti ya mada 3 za AI zenye faida kwa biashara na maelezo mafupi.",
    agent=researcher
)

task_write = Task(
    description=(
        "Chukua mada moja yenye nguvu zaidi kutoka kwenye ripoti ya utafiti na uandike posti moja ya "
        "LinkedIn ya kuelimisha (yenye aya 3-4) na posti moja fupi ya Twitter (chini ya herufi 280)."
    ),
    expected_output="Rasimu ya posti ya LinkedIn na posti ya Twitter.",
    agent=writer
)

task_edit = Task(
    description=(
        "Kagua rasimu za LinkedIn na Twitter zilizopo. Hakikisha lugha ni ya kuvutia na rahisi kueleweka. "
        "Ongeza hashtags 3-5 zinazofaa na CTA mwishoni mwa posti ya LinkedIn."
    ),
    expected_output="Posti zilizohaririwa vizuri na kuhifadhiwa katika muundo wa Markdown.",
    agent=editor,
    output_file="social_media_post.md"  # Hapa ndipo matokeo yatahifadhiwa kiotomatiki
)


# 5. Kusanya Timu yako ya Crew na Kuanzisha Kazi!
marketing_crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[task_research, task_write, task_edit],
    process=Process.sequential,  # Mawakala watafanya kazi mmoja baada ya mwingine
    verbose=True
)

if __name__ == "__main__":
    print("====== Kuanzisha Timu ya Mawakala ======")
    result = marketing_crew.kickoff()
    print("\n====== Kazi Imekamilika! Matokeo yamehifadhiwa kwenye social_media_post.md ======")
