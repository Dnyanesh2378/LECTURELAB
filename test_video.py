
from gemini_client import summarize_youtube_video

# Replace this with your public YouTube lecture URL
video_url = "https://www.youtube.com/watch?v=4IjQ0kw1rdk&t=32s"

print("\nStarting LectureLab Phase 1...\n")

summary = summarize_youtube_video(video_url)

if summary:
    print("\n========== VIDEO SUMMARY ==========\n")
    print(summary)
    print("\n===================================")
else:
    print("Video summarization failed.")
