import streamlit as st
import requests
from datetime import datetime, timedelta

# YouTube API Key
API_KEY = "Enter your API Key here"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Bedtime Warrior Stories Finder (~20 min videos)")

# Input Fields
days = st.number_input("Enter Days to Search (1-30):", min_value=1, max_value=30, value=5)

# Choose search type
search_type = st.selectbox("Search for:", ["Videos (~20 mins)", "Channels"])

# Keywords specific to bedtime warrior stories
keywords = [
    "Bedtime Warrior Stories",
    "Warrior Bedtime Story",
    "Epic Warrior Sleep Story",
    "Fantasy Warrior Bedtime Story",
    "Warrior Legends Bedtime",
    "Warrior Tales for Sleep",
    "Bedtime Stories Warriors",
    "Mythical Warrior Bedtime",
    "Warrior Story Narration Sleep"
]

def parse_duration(duration):
    """Convert ISO8601 duration to minutes"""
    import isodate
    try:
        td = isodate.parse_duration(duration)
        return td.total_seconds() / 60
    except:
        return 0

# Fetch Data Button
if st.button("Find Results"):
    try:
        start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z"
        all_results = []

        for keyword in keywords:
            st.write(f"Searching for keyword: {keyword}")

            if search_type == "Videos (~20 mins)":
                # --- VIDEO SEARCH ---
                search_params = {
                    "part": "snippet",
                    "q": keyword,
                    "type": "video",
                    "order": "viewCount",
                    "publishedAfter": start_date,
                    "maxResults": 10,
                    "key": API_KEY,
                }
                response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
                data = response.json()

                if "items" not in data or not data["items"]:
                    continue

                videos = data["items"]
                video_ids = [v["id"]["videoId"] for v in videos if "id" in v and "videoId" in v["id"]]
                channel_ids = [v["snippet"]["channelId"] for v in videos if "snippet" in v and "channelId" in v["snippet"]]

                if not video_ids:
                    continue

                # Fetch video stats + duration
                stats_params = {"part": "contentDetails,statistics", "id": ",".join(video_ids), "key": API_KEY}
                stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
                stats_data = stats_response.json()

                # Fetch channel stats
                channel_params = {"part": "statistics", "id": ",".join(channel_ids), "key": API_KEY}
                channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
                channel_data = channel_response.json()

                if "items" not in stats_data or "items" not in channel_data:
                    continue

                stats = stats_data["items"]
                channels = channel_data["items"]

                for video, stat, channel in zip(videos, stats, channels):
                    title = video["snippet"].get("title", "N/A")
                    description = video["snippet"].get("description", "")[:200]
                    video_url = f"https://www.youtube.com/watch?v={video['id']['videoId']}"
                    duration_min = parse_duration(stat["contentDetails"]["duration"])
                    views = int(stat["statistics"].get("viewCount", 0))
                    subs = int(channel["statistics"].get("subscriberCount", 0))

                    # ✅ Only accept videos between 18 and 22 minutes
                    if 18 <= duration_min <= 22 and subs < 3000:
                        all_results.append({
                            "Type": "Video",
                            "Title": title,
                            "Description": description,
                            "URL": video_url,
                            "Duration (mins)": round(duration_min, 1),
                            "Views": views,
                            "Subscribers": subs
                        })

            else:
                # --- CHANNEL SEARCH ---
                search_params = {
                    "part": "snippet",
                    "q": keyword,
                    "type": "channel",
                    "order": "date",
                    "maxResults": 5,
                    "key": API_KEY,
                }
                response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
                data = response.json()

                if "items" not in data or not data["items"]:
                    continue

                channel_ids = [ch["snippet"]["channelId"] for ch in data["items"] if "snippet" in ch and "channelId" in ch["snippet"]]

                if not channel_ids:
                    continue

                channel_params = {"part": "snippet,statistics", "id": ",".join(channel_ids), "key": AP
