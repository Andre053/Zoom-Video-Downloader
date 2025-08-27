import requests, base64, sys, os

from os.path import exists
from datetime import datetime
from dateutil import relativedelta
from pathlib import Path

# from Zoom OAuth application, needed to obtain the API token
ACCOUNT_ID = os.getenv("ZOOM_ACCOUNT_ID")
CLIENT_SECRET = os.getenv("ZOOM_CLIENT_SECRET")
CLIENT_ID = os.getenv("ZOOM_CLIENT_ID")

# regeneration of key and setting to variable automatically can cause problems
# can copy and paste the generated API key
API_KEY = os.getenv("ZOOM_API_KEY") # API key expires after some time, must be regenerated
ZOOM_URL = os.getenv("ZOOM_URL") # your specific zoom domain
API_URL = "https://api.zoom.us/v2"

HEADERS = {
    'Authorization': f'Bearer {API_KEY}'
}

# get the token from Zoom, requires account ID, client secret, and client ID from Zoom
def get_token():
    
    secret = f"{CLIENT_ID}:{CLIENT_SECRET}".encode()
    headers = {
        'Host': 'zoom.us',
        'Authorization': f'Basic {base64.b64encode(secret).decode()}'
    }

    data = {
        "grant_type": "account_credentials",
        "account_id": ACCOUNT_ID
    }

    token_res = requests.post('https://zoom.us/oauth/token', headers=headers, data=data)

    if token_res.status_code != 200:
        print("Token not generated")
        sys.exit()
    token = token_res.json()["access_token"]
    print(f"Token generated: {token}") # print token to manually input into code
    
# retrieve all Zoom users, must select from this list
def get_all_users_json():
    params = {
        "page_size": 300
    }
    res = requests.get(API_URL+"/users", headers=HEADERS, params=params)
    
    return res.json()["users"]

# returns user ids by find_users
def filter_users(all_users, find_users):
    users = []
    for u in all_users:
        if u["email"] in find_users:
            print("Found:", u["display_name"])
            users.append({
                "name": u["display_name"],
                "email": u["email"],
                "uid": u["id"]
            })
    return users

# dates to download can be off, this fixes
def gen_dates(start, end):
    start = datetime.strptime(start, "%Y-%m")
    end = datetime.strptime(end, "%Y-%m")

    months = []
    current = start

    while current <= end:
        months.append(current.strftime("%Y-%m-01"))
        current = current + relativedelta.relativedelta(months=1)
    return months

# given uid, gets list of cloud recordings, should only be recording ids
# requires start month and end month in YYYY-MM format
def get_all_user_meetings(uid, start, end):

    dates = gen_dates(start, end)
    all_meetings = []
    for i in range(len(dates)):
        if i == len(dates)-1: break
        params = {
            "page_size": 50,
            "from": dates[i],
            "to": dates[i+1]
        }
        url = f"{API_URL}/users/{uid}/recordings"
        res = requests.get(url, headers=HEADERS, params=params)

        monthly_meetings = res.json()["meetings"] # is a list of meetings for the month

        # add monthly meetings to all meetings list
        for meeting in monthly_meetings:
            processed_meeting_data = process_meeting_data(meeting)
            all_meetings.append(processed_meeting_data)

    return all_meetings

def process_meeting_data(meeting_data):
    
    topic = meeting_data['topic']
    recording_play_passcode = meeting_data['recording_play_passcode']
    start_time = meeting_data['start_time']
    
    recordings = meeting_data["recording_files"]
    download_urls = [] # can be multiple for a meeting

    for record in recordings:
        download_urls.append({
            "url": record["download_url"],
            "ext": record["file_extension"].lower(),
            "typ": record["file_type"]
            })

    meeting_data_processed = {
        "topic": topic,
        "start_time": start_time,
        "recording_passcode": recording_play_passcode,
        "recording_count": len(download_urls),
        "download_urls": download_urls
    }
    return meeting_data_processed


def get_download_name(download_type):
    if download_type == 'MP4':
        return 'VIDEO'
    elif download_type == 'M4A':
        return 'AUDIO'
    else:
        return download_type
    
def generate_recording_path(base_path, meeting_type, filetype, version):
    if version:
        return f"{base_path}\\{meeting_type}-{version}.{filetype}"
    return f"{base_path}\\{meeting_type}.{filetype}"

def download_meeting_recordings(meeting, path):
    # Each meeting has an MP4, an M4a, and a JSON file, optionally a vtt
    meeting_topic = meeting["topic"].strip()
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    
    for char in invalid_chars:
        meeting_topic = meeting_topic.replace(char, '-')

    meeting_name = f"{meeting["start_time"][:10]} - {meeting_topic}"
    dir_path = f"{path}\\{meeting_name}"
    create_directory(dir_path)

    count = 1

    for download in meeting["download_urls"]:
        url = download["url"]
        filetype = download["ext"]
        meet_type = get_download_name(download["typ"])
        params = {
            "downloadformat": filetype.lower()
        }
        res = requests.get(url, headers=HEADERS, params=params)
        count += 1

        recording_path = generate_recording_path(dir_path, meet_type, filetype, None)
        version = 1
        while exists(recording_path): # if multiple meeting recordings in each
            recording_path = generate_recording_path(dir_path, meet_type, filetype, version)
            version += 1
        try:
            with open(recording_path, mode="wb") as f:
                f.write(res.content)
        except:
            print("[ERROR] Download failed for:", recording_path)

    print(f"Downloaded {count-1} recordings to {dir_path}")
    return count-1


def create_directory(path):
    directory_path = Path(path)

    try:
        directory_path.mkdir()
    except FileExistsError:
        pass
    except PermissionError:
        print(f"Permission denied: Unable to create '{directory_path}'.")
    except Exception as e:
        print(f"An error occurred: {e}")
