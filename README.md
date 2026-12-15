# YouTube-to-Knowledge Pipeline

## Overview

An AI-powered educational pipeline that converts YouTube videos into structured learning material and stores the generated knowledge in Google Sheets.

## Features

- Dynamic YouTube URL parsing
- Automatic transcript extraction and cleaning
- Multilingual transcript support
- Token-based hierarchical summarization for long videos
- Professional bulleted key takeaways
- Five application-based multiple-choice questions with answers and rationales
- Pydantic-based structured output validation
- Google Sheets API integration using service account authentication
- Duplicate video detection
- API retry logic with exponential backoff
- User-friendly exception handling

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Gemini 3.5 Flash-Lite | Educational content generation |
| YouTube Transcript API | Transcript extraction |
| Pydantic | Structured output validation |
| Tenacity | API retry mechanism |
| Google Sheets API | Persistent storage |
| Python-dotenv | Environment configuration |

## Project Structure

- `main.py` — Pipeline orchestration
- `transcript.py` — URL parsing and transcript extraction
- `educator.py` — AI generation and hierarchical summarization
- `schemas.py` — Pydantic validation schemas
- `storage.py` — Google Sheets integration
- `requirements.txt` — Project dependencies
- `.env.example` — Environment configuration template
- `.gitignore` — Sensitive file protection

## Installation

1. Clone the repository.
2. Install dependencies using `pip install -r requirements.txt`.
3. Create a `.env` file using `.env.example`.
4. Configure a Gemini API key.
5. Enable Google Sheets API in Google Cloud.
6. Create a service account and save its JSON credentials as `credentials.json`.
7. Create a Google spreadsheet with two worksheets named `Video Summaries` and `Quiz Bank`.
8. Share the spreadsheet with the service account as an Editor.
9. Add the spreadsheet ID to `.env`.

## Usage

Run `python main.py` and enter a YouTube video URL.

The application extracts the transcript, generates educational content, validates the structured response and stores the results in Google Sheets. The updated spreadsheet URL is displayed in the terminal.

Enter `exit` to close the application.

## Testing

The application was successfully tested with short videos, long educational videos, Hindi transcripts, invalid URLs, duplicate videos, disabled captions, unavailable videos and unsupported livestreams.

A long educational transcript containing 34,504 words and 45,288 tokens was successfully processed using hierarchical summarization.

## Limitations

- Videos must have accessible transcripts.
- Generated educational content may require factual verification.
- API usage is subject to provider quotas.
- Concurrent spreadsheet writes are not supported.
- Retry logic is implemented but has not been independently stress-tested.

## Security

API keys and service account credentials are excluded from version control.

## Author

Hansika Kumari  
ML & AI Intern — NoQs Digital  
B.Tech CSE — IIIT Guwahati