import urllib.request
import urllib.parse
import re

def get_youtube_video_id(query):
    try:
        url = 'https://www.youtube.com/results?search_query=' + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        video_ids = re.findall(r'watch\?v=(\S{11})', html)
        if video_ids:
            return video_ids[0]
    except Exception as e:
        print('Error:', e)
    return 'dQw4w9WgXcQ'

print(get_youtube_video_id('day in the life of a software engineer'))
