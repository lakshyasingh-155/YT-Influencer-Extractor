import os
import googleapiclient.discovery
import csv
from datetime import datetime, timedelta
import pytz

# Set your API key here
API_KEY = 'AIzaSyAMpf8FuIkOywvcrK9HvhxaOwjSC7QJe2o'

def get_youtube_service():
    return googleapiclient.discovery.build('youtube', 'v3', developerKey=API_KEY)

def search_videos(query, published_after, max_results=50):
    youtube = get_youtube_service()
    request = youtube.search().list(
        part='snippet',
        q=query,
        maxResults=max_results,
        type='video',
        publishedAfter=published_after,
        order='date'
    )
    response = request.execute()
    return response.get('items', [])

def get_video_details(video_id):
    youtube = get_youtube_service()
    request = youtube.videos().list(
        part='statistics,snippet',
        id=video_id
    )
    response = request.execute()
    items = response.get('items', [])
    return items[0] if items else None

def get_channel_details(channel_id):
    youtube = get_youtube_service()
    request = youtube.channels().list(
        part='snippet,statistics',
        id=channel_id
    )
    response = request.execute()
    items = response.get('items', [])
    return items[0] if items else None

def main():
    keywords = [
        "short video editing", "social media video editing", "tiktok editing"
    ]
    max_results = 50
    channels = []

    european_countries = [
        'AL', 'AD', 'AM', 'AT', 'AZ', 'BY', 'BE', 'BA', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 
        'FI', 'FR', 'GE', 'DE', 'GR', 'HU', 'IS', 'IE', 'IT', 'KZ', 'XK', 'LV', 'LI', 'LT', 
        'LU', 'MT', 'MD', 'MC', 'ME', 'NL', 'MK', 'NO', 'PL', 'PT', 'RO', 'RU', 'SM', 'RS', 
        'SK', 'SI', 'ES', 'SE', 'CH', 'TR', 'UA', 'GB', 'VA'
    ]
    
    # Get the date 12 months ago from today
    twelve_months_ago = datetime.now(pytz.UTC) - timedelta(days=365)
    published_after = twelve_months_ago.isoformat()

    for query in keywords:
        # Search for videos
        videos = search_videos(query, published_after, max_results)
        
        for video in videos:
            video_id = video['id']['videoId']
            video_details = get_video_details(video_id)
            if video_details:
                view_count = int(video_details['statistics'].get('viewCount', 0))
                
                # Check if the video has more than 20k views
                if view_count > 20000:
                    channel_id = video['snippet']['channelId']
                    channel_details = get_channel_details(channel_id)
                    if channel_details:
                        subscriber_count = int(channel_details['statistics'].get('subscriberCount', 0))

                        # Check if the channel has less than 10k subscribers
                        if subscriber_count < 10000:
                            country = channel_details['snippet'].get('country', '').upper()
                            
                            # Check if the channel is based in US, UK, or a European country
                            if country in ['US', 'GB'] or country in european_countries:
                                channel_info = {
                                    'channel_name': channel_details['snippet']['title'],
                                    'channel_id': channel_details['id'],
                                    'subscriber_count': subscriber_count,
                                    'video_id': video_id,
                                    'video_title': video_details['snippet']['title'],
                                    'view_count': view_count,
                                    'channel_url': f"https://www.youtube.com/channel/{channel_details['id']}"
                                }
                                channels.append(channel_info)

    # Print collected channels for debugging purposes
    for channel in channels:
        print(channel)

    # Save results to a CSV file on Desktop
    desktop_path = os.path.join(os.path.expanduser('~'), 'Desktop', 'channels.csv')

    with open(desktop_path, 'w', newline='') as csvfile:
        fieldnames = ['channel_name', 'channel_id', 'subscriber_count', 'video_id', 'video_title', 'view_count', 'channel_url']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for channel in channels:
            writer.writerow(channel)

    print(f"Channels saved to {desktop_path}")

if __name__ == "__main__":
    main()
