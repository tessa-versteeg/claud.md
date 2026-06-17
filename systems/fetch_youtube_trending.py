#!/usr/bin/env python3
"""Haalt de meest bekeken YouTube-video's van de afgelopen N dagen op voor opgegeven zoekwoorden."""
import argparse
import csv
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_KEY = os.environ.get("YOUTUBE_API_KEY")
SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"

DEFAULT_KEYWORDS = [
    "AI automation",
    "AI agent workflow",
    "n8n automation",
    "Zapier AI",
    "AI workflow automation",
]


def search_video_ids(keyword: str, published_after: str, max_results: int) -> list[str]:
    params = {
        "key": YOUTUBE_API_KEY,
        "q": keyword,
        "part": "id",
        "type": "video",
        "order": "viewCount",
        "publishedAfter": published_after,
        "maxResults": max_results,
        "relevanceLanguage": "en",
    }
    response = requests.get(SEARCH_URL, params=params, timeout=30)
    response.raise_for_status()
    return [item["id"]["videoId"] for item in response.json().get("items", [])]


def fetch_video_details(video_ids: list[str]) -> list[dict]:
    details = []
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i : i + 50]
        params = {
            "key": YOUTUBE_API_KEY,
            "id": ",".join(chunk),
            "part": "snippet,statistics",
        }
        response = requests.get(VIDEOS_URL, params=params, timeout=30)
        response.raise_for_status()
        for item in response.json().get("items", []):
            details.append(
                {
                    "video_id": item["id"],
                    "title": item["snippet"]["title"],
                    "channel": item["snippet"]["channelTitle"],
                    "published_at": item["snippet"]["publishedAt"],
                    "views": int(item["statistics"].get("viewCount", 0)),
                    "url": f"https://www.youtube.com/watch?v={item['id']}",
                }
            )
    return details


def main():
    parser = argparse.ArgumentParser(description="Fetch trending AI-automation YouTube video's.")
    parser.add_argument("--keywords", nargs="*", default=DEFAULT_KEYWORDS)
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--top", type=int, default=25)
    parser.add_argument("--max-results-per-keyword", type=int, default=25)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    if not YOUTUBE_API_KEY:
        raise SystemExit("YOUTUBE_API_KEY ontbreekt in .env")

    published_after = (datetime.now(timezone.utc) - timedelta(days=args.days)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    video_ids = set()
    for keyword in args.keywords:
        video_ids.update(search_video_ids(keyword, published_after, args.max_results_per_keyword))

    if not video_ids:
        print("Geen video's gevonden voor de opgegeven keywords/periode. Sheet wordt niet aangepast.")
        return

    videos = fetch_video_details(list(video_ids))
    videos.sort(key=lambda v: v["views"], reverse=True)
    top_videos = videos[: args.top]

    week_label = datetime.now(timezone.utc).strftime("%G-W%V")
    output_path = Path(args.output or f"data/trending_videos_{week_label}.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["video_id", "title", "channel", "views", "published_at", "url"]
        )
        writer.writeheader()
        writer.writerows(top_videos)

    print(f"{len(top_videos)} video's geschreven naar {output_path}")


if __name__ == "__main__":
    main()
