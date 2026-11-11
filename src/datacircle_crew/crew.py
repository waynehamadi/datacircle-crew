from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent

from datacircle_crew.tools import datacircle_tools


@CrewBase
class DatacircleCrew():
    """Finds the best GTM API plan for a job, from Datacircle's open API."""

    agents: list[BaseAgent]
    tasks: list[Task]

    @agent
    def api_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['api_researcher'], # type: ignore[index]
            tools=datacircle_tools(),
            verbose=True
        )

    @agent
    def buying_advisor(self) -> Agent:
        return Agent(
            config=self.agents_config['buying_advisor'], # type: ignore[index]
            verbose=True
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
        )

    @task
    def advice_task(self) -> Task:
        return Task(
            config=self.tasks_config['advice_task'], # type: ignore[index]
            output_file='report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the DatacircleCrew crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
