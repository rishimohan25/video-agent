import os
from crewai.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from gtts import gTTS
import uuid

# 1. Search Tool
search_tool_instance = DuckDuckGoSearchRun()

@tool("Web Search Tool")
def web_search_tool(query: str) -> str:
    """Useful to search the internet about a given topic and return relevant results."""
    return search_tool_instance.invoke(query)


# 2. Text-to-Speech Tool (Malayalam)
@tool("Malayalam TTS Tool")
def malayalam_tts_tool(text: str) -> str:
    """
    Takes Malayalam text as input and converts it into a spoken audio file.
    Returns the file path of the generated audio file.
    """
    # Create an output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)
    
    file_id = str(uuid.uuid4())[:8]
    output_path = f"output/narration_{file_id}.mp3"
    
    try:
        tts = gTTS(text=text, lang='ml', slow=False)
        tts.save(output_path)
        return f"Audio generated successfully at: {output_path}"
    except Exception as e:
        return f"Error generating audio: {e}"


# 3. Video Compiler Tool
@tool("Video Compiler Tool")
def video_compiler_tool(audio_path: str, visual_prompts_english: str) -> str:
    """
    Takes an audio file path and pipe-separated ('|') English prompts describing scenes to generate a dynamic Reel MP4 video.
    """
    try:
        import PIL.Image
        if not hasattr(PIL.Image, 'ANTIALIAS'):
            PIL.Image.ANTIALIAS = getattr(PIL.Image, 'Resampling', PIL.Image).LANCZOS
            
        from moviepy.editor import AudioFileClip, ImageClip, concatenate_videoclips
        import moviepy.video.fx.all as vfx
        import urllib.parse
        import requests
        
        # Load audio to get duration
        audio_clip = AudioFileClip(audio_path)
        total_duration = audio_clip.duration
        
        # Split Prompts
        prompts = [p.strip() for p in visual_prompts_english.split('|') if p.strip()]
        if not prompts:
            prompts = ["Heartwarming children's movie scene"]
            
        scene_duration = total_duration / len(prompts)
        clips = []
        
        for i, raw_prompt in enumerate(prompts):
            enhanced = f"{raw_prompt}, featuring famous Malayalam movie stars Mohanlal and Mammootty, extremely cinematic motion movie quality, highly realistic, heartwarming children's story, 4k portrait"
            safe_prompt = urllib.parse.quote(enhanced)
            
            # Fetch explicitly as 1080x1920 for Reels using Pollinations API (Free unlimited generation without key)
            image_url = f"https://image.pollinations.ai/prompt/{safe_prompt}?width=1080&height=1920&seed={i * 1234}&nologo=true"
            image_path = f"output/scene_{i}.jpg"
            
            print(f"Downloading free scene {i}...")
            response = requests.get(image_url)
            response.raise_for_status()
            with open(image_path, "wb") as f:
                f.write(response.content)
            
            # Build sub-clip
            clip = ImageClip(image_path).set_duration(scene_duration + 0.5)
            
            # Simulate true cinematic "motion video" using a slow Pan/Zoom effect
            # We resize over time by 10% and then crop the center so it fills the screen while moving!
            clip = clip.resize(lambda t: 1 + 0.08 * (t / clip.duration))
            clip = clip.crop(x_center=540, y_center=960, width=1080, height=1920)
            
            if i > 0:
                clip = clip.crossfadein(0.5)
            clips.append(clip)
            
        # Stitch all clips with composition method so crossfades execute properly
        final_video = concatenate_videoclips(clips, padding=-0.5, method="compose")
        
        # Set final duration matching EXACT audio length so the crossfade overlap doesn't misalign the end.
        final_video = final_video.set_duration(total_duration)
        final_video = final_video.set_audio(audio_clip)
        
        output_file = "output/final_reel.mp4"
        final_video.write_videofile(output_file, fps=24, codec="libx264", audio_codec="aac")
        
        return f"Final cinematic motion reel compiled successfully at: {output_file}"
    except Exception as e:
        return f"Error compiling video: {e}"
