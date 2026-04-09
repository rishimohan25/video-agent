import os
import time
from crewai import Agent, Task, Crew, Process
from tools import web_search_tool, malayalam_tts_tool, video_compiler_tool
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def log_error(step_name, exception):
    """Helper function to log errors to a file"""
    os.makedirs("agent_state", exist_ok=True)
    with open("agent_state/error_log.txt", "a") as f:
        f.write(f"[{time.ctime()}] Error in {step_name}: {str(exception)}\n")

def main():
    # LiteLLM (which powers CrewAI) expects the GEMINI_API_KEY environment variable. 
    # If the user only set GOOGLE_API_KEY, let's map it over automatically.
    if os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
        os.environ["GEMINI_API_KEY"] = os.getenv("GOOGLE_API_KEY")

    # In modern CrewAI, we can simply pass the model string and litellm handles it completely.
    llm_string = "gemini/gemini-3.1-flash-lite-preview"
    
    # Create the state folder if it doesn't exist
    os.makedirs("agent_state", exist_ok=True)

    # --- 1. Agents ---

    researcher = Agent(
        role="Expert Children's Storyteller",
        goal="Find or create a heartwarming, moral-based Malayalam children's story. CRITICAL: The story MUST NOT be a ghost story.",
        backstory="You are a renowned storyteller who crafts beautiful children's tales. You completely avoid scary themes and instead imagine famous Malayalam movie stars (like Mohanlal and Mammootty) as the central characters.",
        verbose=True,
        allow_delegation=False,
        tools=[web_search_tool],
        llm=llm_string
    )

    scriptwriter = Agent(
        role="Malayalam Movie Screenwriter",
        goal="Take the children's story and write a dynamic 60-second Malayalam movie script. The script should explicitly format scenes casting famous Malayalam movie stars (Mohanlal, Mammootty, Fahadh) as the primary characters to be generated in video.",
        backstory="You are an award-winning Malayalam screenwriter who brings stories to life. "
                  "You know how to write evocative Malayalam narration and describe scenes involving famous stars.",
        verbose=True,
        allow_delegation=False,
        tools=[], # Uses LLM capability to translate and write
        llm=llm_string
    )

    video_producer = Agent(
        role="AI Video Creator",
        goal="Parse the Malayalam script to generate an MP3 audio narration and compile it into a final MP4 video file.",
        backstory="You are a technical video producer capable of using tools to convert text to speech and render basic video files.",
        verbose=True,
        allow_delegation=False,
        tools=[malayalam_tts_tool, video_compiler_tool],
        llm=llm_string
    )

    # --- 2. Sequential Checkpointed Execution ---

    # STEP 1: Research
    research_path = "agent_state/1_research_output.txt"
    if os.path.exists(research_path):
        print(">> [Checkpoint] Found existing research! Skipping Research Task...")
        with open(research_path, "r", encoding="utf-8") as f:
            research_summary = f.read()
    else:
        print(">> [Execution] Starting Research Task...")
        try:
            research_task = Task(
                description="Search the web for a compelling, moral-based Malayalam children's story. It must NOT be a ghost story. "
                            "It should be heartwarming. Synthesize the plot into a 3-paragraph English summary featuring Malayalam movie stars as characters.",
                expected_output="A 3-paragraph English summary covering the characters (casted as Malayalam movie stars), plot, and moral of the fable.",
                agent=researcher
            )
            crew1 = Crew(agents=[researcher], tasks=[research_task], verbose=True)
            research_summary = str(crew1.kickoff())
            
            with open(research_path, "w", encoding="utf-8") as f:
                f.write(research_summary)
            print(">> [Success] Research saved to checkpoint.")
        except Exception as e:
            print(f"\n[!] Error in Research Task. Check agent_state/error_log.txt")
            log_error("Research Task", e)
            return

    # STEP 2: Scriptwriting
    script_path = "agent_state/2_script_output.txt"
    if os.path.exists(script_path):
        print(">> [Checkpoint] Found existing script! Skipping Scriptwriting Task...")
        with open(script_path, "r", encoding="utf-8") as f:
            malayalam_script = f.read()
    else:
        print(">> [Execution] Starting Scriptwriting Task...")
        try:
            scriptwriting_task = Task(
                description=f"Using the English summary provided below, write a full 60-second video script entirely in Malayalam language.\n\n"
                            f"SUMMARY TO BASE SCRIPT ON:\n{research_summary}\n\n"
                            "The script should only contain the Malayalam text that needs to be spoken (the narration). "
                            "Do NOT include stage directions or English text in the final output string, just pure Malayalam narration.",
                expected_output="A string of plain Malayalam text suitable for narration.",
                agent=scriptwriter
            )
            crew2 = Crew(agents=[scriptwriter], tasks=[scriptwriting_task], verbose=True)
            malayalam_script = str(crew2.kickoff())
            
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(malayalam_script)
            print(">> [Success] Script saved to checkpoint.")
        except Exception as e:
            print(f"\n[!] Error in Scriptwriting Task. Check agent_state/error_log.txt")
            log_error("Scriptwriting Task", e)
            return

    # STEP 3: Video Production
    video_path = "agent_state/3_video_output.txt"
    if os.path.exists(video_path):
        print(">> [Checkpoint] Found existing video paths! Video production already complete.")
        with open(video_path, "r", encoding="utf-8") as f:
            final_video_path = f.read()
        print(f"Video is at: {final_video_path}")
    else:
        print(">> [Execution] Starting Video Production Task...")
        try:
            video_creation_task = Task(
                description=f"Take the pure Malayalam narration from the scriptwriter below:\n\n"
                            f"SCRIPT TO USE:\n{malayalam_script}\n\n"
                            "1. Use 'Malayalam TTS Tool' on the text to generate an MP3 audio file. "
                            "2. Break down the script into 3 or 4 distinct visual scenes. Create a SHORT English description for each scene, separated by the '|' pipe character (e.g. 'A yakshi in forest | A terrified priest | The priest chanting'). "
                            "3. Once you have the MP3 file path, use the 'Video Compiler Tool', passing the audio path and your pipe-separated visual descriptions to generate the Reel! "
                            "Return the final video file path.",
                expected_output="The local file path to the final generated MP4 video.",
                agent=video_producer
            )
            crew3 = Crew(agents=[video_producer], tasks=[video_creation_task], verbose=True)
            final_video_path = str(crew3.kickoff())
            
            with open(video_path, "w", encoding="utf-8") as f:
                f.write(final_video_path)
            print(">> [Success] Video generated and state saved to checkpoint.")
            
            print("\n######################")
            print("FINAL RESULT")
            print("######################")
            print(final_video_path)
            
        except Exception as e:
            print(f"\n[!] Error in Video Production Task. Check agent_state/error_log.txt")
            log_error("Video Production Task", e)
            return


if __name__ == "__main__":
    print("Welcome to the Malayalam Mythical Story Checkpointed Video Agent!")
    
    if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GOOGLE_API_KEY is not set. Please set it in a .env file or environment variables.")
    else:
        main()