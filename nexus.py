import os


def generate_roadmap(topic: str, duration_months: int) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    from crewai import Agent, Crew, LLM, Process, Task
    from crewai.tools import BaseTool
    from langchain_community.tools import DuckDuckGoSearchRun

    class SearchTool(BaseTool):
        name: str = "web search"
        description: str = "Search the web for current information on the requested topic."

        def _run(self, query: str) -> str:
            return DuckDuckGoSearchRun().run(query)

    llm = LLM(
        model=os.getenv("GROQ_MODEL", "groq/llama-3.3-70b-versatile"),
        api_key=api_key,
    )
    researcher = Agent(
        role="Research analyst",
        goal="Find current, useful developments about {topic} and cite their source URLs.",
        backstory="You are a careful analyst who distinguishes evidence from speculation.",
        tools=[SearchTool()],
        llm=llm,
        max_iter=3,
        verbose=False,
    )
    strategist = Agent(
        role="Learning roadmap architect",
        goal="Create a realistic, actionable learning plan for {topic}.",
        backstory="You are an experienced engineering educator.",
        llm=llm,
        max_iter=3,
        verbose=False,
    )
    research_task = Task(
        description=(
            "Research current developments in {topic}. Prioritize recent, reliable sources "
            "and include a source URL for each important claim."
        ),
        expected_output="A concise research brief with key findings and source URLs.",
        agent=researcher,
    )
    roadmap_task = Task(
        description=(
            "Using the research brief, create a {duration_months}-month learning roadmap "
            "for {topic}. Include monthly goals, weekly activities, and a practical project. "
            "Keep references to the source URLs in the final answer."
        ),
        expected_output="A structured month-by-month roadmap with weekly activities and sources.",
        agent=strategist,
    )
    crew = Crew(
        agents=[researcher, strategist],
        tasks=[research_task, roadmap_task],
        process=Process.sequential,
        verbose=False,
    )
    result = crew.kickoff(
        inputs={"topic": topic, "duration_months": duration_months}
    )
    return str(getattr(result, "raw", result))


if __name__ == "__main__":
    print(generate_roadmap("AI and software engineering", 3))