import os
from crewai import Agent, Task, Crew, LLM
import crewai.llms.cache as _crewai_cache
from tools import write_word_document
from dotenv import load_dotenv

# BUG FIX: Prevent CrewAI from sending unsupported Anthropic cache tags to Groq
_crewai_cache.mark_cache_breakpoint = lambda msg: msg

load_dotenv()

# Initialize the Groq LLM using CrewAI's native LLM wrapper and active 3.3 model
groq_llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    temperature=0.3,
    api_key=os.getenv("GROQ_API_KEY")
)

def run_autonomous_agent(user_request: str) -> str:
    # 1. Define the Persona
    doc_agent = Agent(
        role='Senior Business Analyst',
        goal='Understand requests, structure business documents, generate content, and save them as .docx files.',
        backstory='You are an expert at breaking down ambiguous requests, making reasonable professional assumptions, and writing polished business documents.',
        verbose=True,
        allow_delegation=False,
        tools=[write_word_document],
        llm=groq_llm
    )

    # 2. Define the Execution Task
    task = Task(
        description=f"""
        Analyze the following request: "{user_request}"
        
        Step 1: Determine the structure and full content required for this document. If information is missing or ambiguous, make reasonable professional assumptions to fill in the gaps.
        Step 2: Draft the complete content.
        Step 3: You MUST execute the 'Document Writer Tool' to save the final drafted content. 
        """,
        expected_output="A brief summary stating what document was created, the assumptions made, and confirmation of the file path.",
        agent=doc_agent
    )

    # 3. Orchestrate and Execute
    crew = Crew(
        agents=[doc_agent],
        tasks=[task]
    )
    
    # Run the agent
    result = crew.kickoff()
    return str(result)