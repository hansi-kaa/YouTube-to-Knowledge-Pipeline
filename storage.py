
import os
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from tenacity import (
    retry,
    stop_after_attempt,
    wait_random_exponential,
    retry_if_exception
)


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")

CREDENTIALS_FILE = BASE_DIR / os.getenv(
    "GOOGLE_CREDENTIALS_FILE",
    "credentials.json"
)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets"
]

SUMMARY_HEADERS = [
    "Video ID",
    "Source URL",
    "Language",
    "Key Takeaways",
    "Processed At"
]

QUIZ_HEADERS = [
    "Video ID",
    "Question Number",
    "Question",
    "Option A",
    "Option B",
    "Option C",
    "Option D",
    "Correct Answer",
    "Rationale"
]


def get_service():

    if not SPREADSHEET_ID:
        raise ValueError("SPREADSHEET_ID is missing.")

    if not CREDENTIALS_FILE.exists():
        raise FileNotFoundError(
            "Google credentials file not found."
        )

    credentials = Credentials.from_service_account_file(
        str(CREDENTIALS_FILE),
        scopes=SCOPES
    )

    return build(
        "sheets",
        "v4",
        credentials=credentials,
        cache_discovery=False
    )


def is_retryable(error):

    if isinstance(error, HttpError):
        return error.resp.status in (
            408, 429, 500, 502, 503, 504
        )

    return isinstance(
        error,
        (ConnectionError, TimeoutError, OSError)
    )


@retry(
    stop=stop_after_attempt(4),
    wait=wait_random_exponential(multiplier=2, max=60),
    retry=retry_if_exception(is_retryable),
    reraise=True
)
def execute_request(request):

    return request.execute()


def initialize_sheets(service):

    body = {
        "valueInputOption": "RAW",
        "data": [
            {
                "range": "'Video Summaries'!A1:E1",
                "values": [SUMMARY_HEADERS]
            },
            {
                "range": "'Quiz Bank'!A1:I1",
                "values": [QUIZ_HEADERS]
            }
        ]
    }

    request = service.spreadsheets().values().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body=body
    )

    execute_request(request)


def get_sheet_rows(service, sheet_name, columns):

    request = service.spreadsheets().values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=f"'{sheet_name}'!{columns}"
    )

    response = execute_request(request)

    return response.get("values", [])


def video_exists(service, video_id):

    rows = get_sheet_rows(
        service,
        "Video Summaries",
        "A2:A"
    )

    return any(
        row and row[0] == video_id
        for row in rows
    )


def save_knowledge(transcript, knowledge, source_url):

    service = get_service()

    initialize_sheets(service)

    video_id = transcript["video_id"]

    sheet_url = (
        "https://docs.google.com/spreadsheets/d/"
        f"{SPREADSHEET_ID}/edit"
    )

    if video_exists(service, video_id):

        print("Video already exists in the repository.")
        return sheet_url

    summary = "\n".join(
        f"• {point}"
        for point in knowledge.key_takeaways
    )

    timestamp = datetime.now(timezone.utc).isoformat()

    summary_row = [
        video_id,
        source_url,
        transcript["language"],
        summary,
        timestamp
    ]

    quiz_rows = []

    for index, question in enumerate(
        knowledge.quiz,
        start=1
    ):

        quiz_rows.append([
            video_id,
            index,
            question.question,
            question.option_a,
            question.option_b,
            question.option_c,
            question.option_d,
            question.correct_answer,
            question.rationale
        ])

    existing_summaries = get_sheet_rows(
        service,
        "Video Summaries",
        "A:E"
    )

    existing_quiz = get_sheet_rows(
        service,
        "Quiz Bank",
        "A:I"
    )

    summary_start = len(existing_summaries) + 1
    quiz_start = len(existing_quiz) + 1
    quiz_end = quiz_start + len(quiz_rows) - 1

    body = {
        "valueInputOption": "RAW",
        "data": [
            {
                "range": (
                    f"'Video Summaries'!"
                    f"A{summary_start}:E{summary_start}"
                ),
                "values": [summary_row]
            },
            {
                "range": (
                    f"'Quiz Bank'!"
                    f"A{quiz_start}:I{quiz_end}"
                ),
                "values": quiz_rows
            }
        ]
    }

    request = service.spreadsheets().values().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body=body
    )

    execute_request(request)

    print("Summary saved successfully.")
    print(f"{len(quiz_rows)} quiz questions saved successfully.")

    return sheet_url


if __name__ == "__main__":

    try:

        service = get_service()

        request = service.spreadsheets().get(
            spreadsheetId=SPREADSHEET_ID
        )

        result = execute_request(request)

        print("Google Sheets authentication successful!")
        print("Spreadsheet:", result["properties"]["title"])

        initialize_sheets(service)

        print("Worksheet headers initialized successfully.")

    except Exception as error:

        print("Google Sheets connection failed:")
        print(error)
