
from transcript import fetch_transcript, extract_video_id
from educator import generate_knowledge

from storage import (
    get_service,
    initialize_sheets,
    video_exists,
    save_knowledge,
    SPREADSHEET_ID
)

from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    VideoUnavailable,
    VideoUnplayable,
    NoTranscriptFound,
    RequestBlocked,
    IpBlocked
)

from googleapiclient.errors import HttpError
from google.genai import errors
from requests.exceptions import RequestException
from httpx import TransportError


def process_video(url):

    # Stage 1: Validate the YouTube URL
    print("\n[1/5] Validating YouTube URL...")

    video_id = extract_video_id(url)

    print("Video ID:", video_id)

    # Stage 2: Check persistent storage
    print("\n[2/5] Checking knowledge repository...")

    service = get_service()
    initialize_sheets(service)

    if video_exists(service, video_id):

        print("This video has already been processed.")
        print("Duplicate processing avoided.")

        print(
            "Google Sheet:",
            f"https://docs.google.com/spreadsheets/d/"
            f"{SPREADSHEET_ID}/edit"
        )

        return

    # Stage 3: Extract and clean transcript
    print("\n[3/5] Extracting video transcript...")

    transcript = fetch_transcript(url)

    print("Language:", transcript["language"])
    print("Auto-generated:", transcript["is_generated"])
    print("Word count:", len(transcript["text"].split()))
    print("Character count:", len(transcript["text"]))

    # Stage 4: Generate and validate knowledge
    print("\n[4/5] Generating educational content...")

    knowledge = generate_knowledge(transcript["text"])

    print("\nKEY TAKEAWAYS")
    print("-" * 50)

    for point in knowledge.key_takeaways:
        print(f"- {point}")

    print("\nAPPLICATION-BASED QUIZ")
    print("-" * 50)

    for index, question in enumerate(
        knowledge.quiz,
        start=1
    ):

        print(f"\nQ{index}. {question.question}")

        print(f"A. {question.option_a}")
        print(f"B. {question.option_b}")
        print(f"C. {question.option_c}")
        print(f"D. {question.option_d}")

        print("Correct answer:", question.correct_answer)
        print("Rationale:", question.rationale)

    # Stage 5: Save generated content
    print("\n[5/5] Saving knowledge to Google Sheets...")

    sheet_url = save_knowledge(
        transcript,
        knowledge,
        url
    )

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)

    print("Video ID:", video_id)
    print("Key takeaways:", len(knowledge.key_takeaways))
    print("Quiz questions:", len(knowledge.quiz))
    print("Google Sheet:", sheet_url)


def main():

    print("=" * 60)
    print("YOUTUBE-TO-KNOWLEDGE PIPELINE")
    print("=" * 60)

    print("Convert YouTube videos into structured knowledge.")
    print("Enter 'exit' to close the application.")

    while True:

        try:

            url = input("\nEnter YouTube URL: ").strip()

            if url.lower() in ("exit", "quit"):
                print("Application closed.")
                break

            if not url:
                print("Please enter a valid YouTube URL.")
                continue

            process_video(url)

        # Handle manual application termination
        except (KeyboardInterrupt, EOFError):

            print("\nApplication stopped by user.")
            break

        # Handle disabled captions
        except TranscriptsDisabled:

            print("\nSubtitles are disabled for this video.")
            print("Please try a video with available captions.")

        # Handle unavailable or deleted videos
        except VideoUnavailable:

            print("\nThis video is unavailable or has been removed.")
            print("Please check the URL or try another video.")

        # Handle unplayable videos and livestreams
        except VideoUnplayable:

            print("\nThis video cannot currently be played.")
            print("It may be restricted or an unavailable livestream.")

        # Handle missing transcripts
        except NoTranscriptFound:

            print("\nNo suitable transcript was found.")
            print("Please try another video.")

        # Handle blocked YouTube requests
        except (RequestBlocked, IpBlocked):

            print("\nYouTube has blocked transcript requests.")
            print("Please try again later.")

        # Handle missing credentials
        except FileNotFoundError:

            print("\nA required configuration file is missing.")
            print("Check that credentials.json exists in the project folder.")

        # Handle Google Sheets API errors
        except HttpError as error:

            status = error.resp.status

            if status == 400:

                print("\nInvalid Google Sheets request.")
                print("Check the worksheet names and configuration.")

            elif status == 401:

                print("\nGoogle authentication failed.")
                print("Check your service account credentials.")

            elif status == 403:

                print("\nGoogle Sheets access denied.")
                print("Check API activation and Editor permissions.")

            elif status == 404:

                print("\nGoogle spreadsheet could not be found.")
                print("Check the spreadsheet ID and access permissions.")

            elif status == 429:

                print("\nGoogle Sheets API rate limit exceeded.")
                print("Please wait before trying again.")

            elif status >= 500:

                print("\nGoogle Sheets service is temporarily unavailable.")
                print("Please try again later.")

            else:

                print(f"\nGoogle Sheets API error: {status}")

        # Handle Gemini API errors
        except errors.APIError as error:

            status = error.code

            if status == 429:

                print("\nGemini API rate limit or quota exceeded.")
                print("Please wait or check your available API quota.")

            elif status in (401, 403):

                print("\nGemini API authentication failed.")
                print("Check your API key and permissions.")

            elif status == 404:

                print("\nThe configured Gemini model is unavailable.")
                print("Check the model name in educator.py.")

            elif status in (500, 502, 503, 504):

                print("\nGemini service is temporarily unavailable.")
                print("Please try again later.")

            else:

                print(f"\nGemini API error: {status}")
                print("Details:", error)

        # Handle network and connection failures
        except (
            ConnectionError,
            TimeoutError,
            RequestException,
            TransportError
        ):

            print("\nNetwork connection failed.")
            print("Check your internet connection and try again.")

        # Handle invalid inputs and validation errors
        except ValueError as error:

            print(f"\nValidation error: {error}")

        # Handle unexpected errors
        except Exception as error:

            print("\nPipeline could not complete.")
            print("Error type:", type(error).__name__)
            print("Details:", error)
            print("Please resolve the issue or try another video.")


if __name__ == "__main__":
    main()

