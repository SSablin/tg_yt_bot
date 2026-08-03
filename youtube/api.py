import logging

logger = logging.getLogger(__name__)

import aiohttp

from config import YOUTUBE_API_KEY

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


async def search_videos(query: str, page_token: str):
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": 6,
        "key": YOUTUBE_API_KEY,
    }

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(YOUTUBE_SEARCH_URL, params=params) as response:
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
                print(videos, next_page_token, prev_page_token)
                return videos, next_page_token, prev_page_token

        except aiohttp.ClientError as e:
            logger.error(f"Error with api response to YouTube API: {e}")
            return [], None, None
        except (aiohttp.ClientResponseError, aiohttp.ContentTypeError, ValueError) as e:
            logger.error(f"Error parsing YouTube API response: {e}")
            return [], None, None
