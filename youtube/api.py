import logging

import aiohttp

from config import YOUTUBE_API_KEY

logger = logging.getLogger(__name__)
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


async def search_videos(
    query: str, page_token: str | None = None
) -> tuple[list[dict], str | None, str | None]:
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": 6,
        "key": YOUTUBE_API_KEY,
    }
    if page_token:
        params["pageToken"] = page_token

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(YOUTUBE_SEARCH_URL, params=params) as response:
                response.raise_for_status()
                data = await response.json()

                videos = []
                for item in data.get("items", []):
                    video_id = item.get("id", {}).get("videoId")
                    title = item.get("snippet", {}).get("title", "No title")
                    if video_id:
                        videos.append({"videoId": video_id, "title": title})

                next_page_token = data.get("nextPageToken")
                prev_page_token = data.get("prevPageToken")

                logger.info(f"Found: {len(videos)} videos for query {query}")
                return videos, next_page_token, prev_page_token

        except aiohttp.ClientResponseError as e:
            logger.error(f"YouTube API error (status {e.status}): {e.message}")
            return [], None, None
        except aiohttp.ClientError as e:
            logger.error(f"Network/connection error: {e}")
            return [], None, None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return [], None, None
