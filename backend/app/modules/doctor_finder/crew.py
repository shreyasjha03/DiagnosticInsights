"""
CrewAI implementation for doctor recommendations.
"""
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool, ScrapeWebsiteTool
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# We'll avoid using the decorators due to compatibility issues
class DoctorFinderCrew():
    """Crew for finding doctor recommendations."""
    
    def __init__(self):
        """Initialize the crew with agents and tasks."""
        # Debug print statements for path troubleshooting
        print(f"Current directory: {os.getcwd()}")
        
        # Print environment variables for debugging
        serper_key = os.getenv("SERPER_API_KEY", "")
        openai_key = os.getenv("OPENAI_API_KEY", "")
        print(f"SERPER_API_KEY: {'Found (length: ' + str(len(serper_key)) + ')' if serper_key else 'Not Found'}")
        print(f"OPENAI_API_KEY: {'Found (length: ' + str(len(openai_key)) + ')' if openai_key else 'Not Found'}")
        
        # Determine proper model name from .env settings
        env_model = os.getenv("MODEL", "gpt-3.5-turbo-16k")
        print(f"Using model from env: {env_model}")
        
        # Create agents
        self.researcher = self._create_researcher_agent(model_name=env_model)
        self.reporting_analyst = self._create_reporting_analyst_agent(model_name=env_model)
        
        # Create tasks
        self.research_task = self._create_research_task()
        self.reporting_task = self._create_reporting_task()
        
        # Create crew
        self._crew = self._create_crew()
    
    def _create_researcher_agent(self, model_name="gpt-3.5-turbo-16k") -> Agent:
        """Create a researcher agent for finding doctors."""
        serper_key = os.getenv("SERPER_API_KEY", "")
        if not serper_key:
            print("WARNING: SERPER_API_KEY not found in environment!")
            
        return Agent(
            role="Doctor Research Specialist",
            goal="Find detailed information about {doctor_specialization}s in {location}, including their experience, fees, and availability.",
            backstory="You are an expert in gathering comprehensive healthcare provider information. Your specialty is finding accurate details about doctors' experience, consultation fees, and available time slots.",
            tools=[
                SerperDevTool(api_key=serper_key), 
                ScrapeWebsiteTool()
            ],
            verbose=True,
            llm=model_name  # Specify actual model name, not just the provider
        )

    def _create_reporting_analyst_agent(self, model_name="gpt-3.5-turbo-16k") -> Agent:
        """Create a reporting analyst agent for formatting doctor information."""
        return Agent(
            role="Doctor Information Analyst",
            goal="Create a structured JSON file with specific doctor details.",
            backstory="You are a data specialist who organizes healthcare information into clean, structured JSON format. You ensure all required fields are properly formatted and complete.",
            verbose=True,
            llm=model_name  # Specify actual model name, not just the provider
        )
    
    def _create_research_task(self) -> Task:
        """Create a task for researching doctors."""
        return Task(
            description="Search for {doctor_specialization}s in {location} and collect the following specific information: - Doctor's full name - Years of experience - Consultation fees - Hospital or clinic name - Hospital or clinic address. Ensure all information is current and verified.",
            expected_output="A detailed list of doctors with their experience, fees, and hospital/clinic details.",
            agent=self.researcher
        )

    def _create_reporting_task(self) -> Task:
        """Create a task for formatting doctor information."""
        return Task(
            description="Create a JSON file named 'doc_info.json' containing an array of doctor information. For each doctor, include: - Full_Name - Years_of_Experience (as a number) - Consultation_Fees (as a number) - Hospital_or_Clinic_Name - Hospital_or_Clinic_Address",
            expected_output="A properly formatted JSON file containing all doctor information.",
            agent=self.reporting_analyst,
            output_file='doc_info.json'
        )

    def _create_crew(self) -> Crew:
        """Creates the doctor finder crew."""
        return Crew(
            agents=[self.researcher, self.reporting_analyst], 
            tasks=[self.research_task, self.reporting_task], 
            process=Process.sequential,
            verbose=True,
        )
    
    def crew(self) -> Crew:
        """Return the crew instance."""
        return self._crew 