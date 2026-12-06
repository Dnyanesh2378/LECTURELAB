from gemini_client import summarize_youtube_video


VIDEO_URL = "https://www.youtube.com/watch?v=9hE5-98ZeCg"


def main():
    try:
        print("Testing Gemini YouTube video processing...")

        summary = summarize_youtube_video(VIDEO_URL)

        print("\nVideo summary:")
        print(summary)

    except Exception as error:
        print(f"\nTest failed: {error}")


if __name__ == "__main__":
    main()