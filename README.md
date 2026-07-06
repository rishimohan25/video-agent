# Malayalam Mythical Story Checkpointed Video Agent

This project is an autonomous multi-agent workflow that researches heartwarming Malayalam children's stories, casts famous Malayalam movie stars as characters, and produces a cinematic motion video reel. The system uses free AI models to generate high-quality portrait imagery, applies programmatic cinematic pan/zoom motion effects to simulate a movie-like experience, and ensures the entire workflow is state-aware, allowing it to resume from the last successful step if interrupted.

## Features

- **Multi-Agent Architecture (CrewAI)**: Utilizes specialized AI agents for Research, Scriptwriting, and Video Production.
- **Automated Web Research**: Uses DuckDuckGo Search to find heartwarming, non-scary, moral-based kids' stories.
- **Malayalam Text-to-Speech**: Integrates `gTTS` to generate natural-sounding Malayalam audio narration.
- **AI Image Generation**: Uses free AI image models via Pollinations AI to generate stunning, 4K, realistic portrait scenes featuring familiar Malayalam movie stars.
- **Automated Video Compilation**: Relies on MoviePy to dynamically compile audio and images, adding cinematic crossfades and dynamic pan/zoom motion effects.
- **State Checkpointing**: The execution is divided into three saved stages (Research, Scriptwriting, Video Production). If a step fails, the script will automatically resume from the last completed checkpoint.

## Prerequisites

- **Python**: 3.9 or higher is recommended.
- **API Key**: A valid Google API Key (`GOOGLE_API_KEY`) or Gemini API Key (`GEMINI_API_KEY`) to run the language models (uses `gemini-3.1-flash-lite-preview` by default).

## Installation

1. **Clone the repository** (or download the source):
   ```bash
   git clone https://github.com/rishimohan25/video-agent.git
   cd video-agent
   ```

2. **Set up a Virtual Environment**:
   ```bash
   python3 -m venv video_env
   source video_env/bin/activate  # On macOS/Linux
   # or on Windows: video_env\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**:
   Create a `.env` file in the project's root directory and add your API key:
   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   ```

## Usage

Simply run the main entry point:

```bash
python main.py
```

The script will sequentially execute three tasks:
1. **Research Task**: Generates a 3-paragraph summary of a story and saves it to `agent_state/1_research_output.txt`.
2. **Scriptwriting Task**: Converts the story summary into a pure Malayalam spoken script and saves it to `agent_state/2_script_output.txt`.
3. **Video Production Task**: Takes the Malayalam script, synthesizes it into an MP3 file, queries Pollinations AI for dynamic visuals, applies cinematic pan/zoom effects, and saves the final Reel (`.mp4`) in the `output/` directory. Checkpoint path is saved to `agent_state/3_video_output.txt`.

### Checkpoints
If you wish to force the agent to start over or repeat a specific step, simply delete the respective output text file located inside the `agent_state/` directory.
