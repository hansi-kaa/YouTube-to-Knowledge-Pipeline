
import re
import html
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url):
    """Extract the video ID from supported YouTube URLs."""

    url = url.strip()

    if not url.startswith(("https://", "http://")):
        url = "https://" + url

    parsed = urlparse(url)
    hostname = parsed.hostname or ""
    video_id = None

    if hostname == "youtu.be":
        video_id = parsed.path.strip("/").split("/")[0]

    elif hostname in (
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "music.youtube.com"
    ):
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [None])[0]

        elif parsed.path.startswith(("/shorts/", "/embed/", "/live/")):
            video_id = parsed.path.split("/")[2]

    if not video_id or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Invalid or unsupported YouTube video URL.")

    return video_id


def clean_transcript(transcript):
    """Convert transcript segments into continuous text."""

    text = " ".join(segment.text for segment in transcript)

    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", "", text)

    text = re.sub(
        r"\[(?:music|applause|laughter|silence)\]",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        raise ValueError("The extracted transcript is empty.")

    return text


def fetch_transcript(url):
    """Retrieve and clean an available YouTube transcript."""

    video_id = extract_video_id(url)

    api = YouTubeTranscriptApi()
    transcript_list = api.list(video_id)

    available = list(transcript_list)

    if not available:
        raise ValueError("No transcripts are available.")

    # Prefer English, followed by Hindi, then other languages.
    # Within each language, prefer manually created captions.
    def priority(item):
        language = item.language_code.lower()

        if language.startswith("en"):
            rank = 0
        elif language.startswith("hi"):
            rank = 1
        else:
            rank = 2

        return rank, item.is_generated

    selected = sorted(available, key=priority)[0]

    transcript = selected.fetch()
    cleaned_text = clean_transcript(transcript)

    return {
        "video_id": video_id,
        "language": selected.language,
        "language_code": selected.language_code,
        "is_generated": selected.is_generated,
        "text": cleaned_text
    }


if __name__ == "__main__":

    try:
        url = input("Enter YouTube video URL: ")

        result = fetch_transcript(url)

        print("\nTranscript extracted successfully!")
        print("Video ID:", result["video_id"])
        print("Language:", result["language"])
        print("Automatically generated:", result["is_generated"])
        print("Word count:", len(result["text"].split()))
        print("Character count:", len(result["text"]))

        print("\nTranscript Preview:")
        print(result["text"][:1000])

    except Exception as error:
        print("\nTranscript extraction failed:")
        print(error)
