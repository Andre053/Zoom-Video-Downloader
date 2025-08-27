import tools, sys, os

def main():
    # ISSUE: cannot set token to API KEY, must copy paste...
    #tools.get_token() # when token expires, regenerate and input into code

    all_users_json = tools.get_all_users_json()

    # zoom emails of users to get downloads for 
    get_users = [
        "email@example.com"
        ]

    input(f"Start program with the following users: {get_users}?")

    users = tools.filter_users(all_users_json, get_users)
    
    if len(users) != len(users):
        print("Users searched for not equal to user IDs found. Error.")
        sys.exit()
    
    input("Continue to list recordings...")

    # list cloud recordings, includes all meeting data
    meetings = {}

    # processing should be done here
    for user in users:
        # must give YYYY-MM start and end to get recordings from, must give an extra month to end date
        print("Dates to gather meeting recordings from (YYYY-MM)")
        start = input("Start date: ")
        end = input("End date (not included): ")
        print("Getting meetings from", start, "to", end)
        user_meetings = tools.get_all_user_meetings(user["uid"], start, end)
        meetings[user["uid"]] = user_meetings # list of processed meeting data
        total_recordings = sum(x["recording_count"] for x in user_meetings)
        print(f"\n\n{user["name"]} has a total of {len(user_meetings)} meetings and {total_recordings} recordings from {start} to {end}")
        
    input("Processed meeting data. Continue to download recordings...")

    base_path = os.getenv("ZOOM_DOWNLOAD_PATH") # where to download recordings to

    # creates a directory for each user containing all meetings over time frame
    for user in users:
        print(f"Downloading recordings for {user["name"]}")
        total_recordings = len(meetings[user["uid"]])
        total_downloads = 0
        meeting_count = 0

        user_path = f"{base_path}\\{user["name"]}"
        tools.create_directory(user_path)

        for meeting in meetings[user["uid"]]:
            download_count = tools.download_meeting_recordings(meeting, user_path)
            total_downloads += download_count
            meeting_count += 1
            print(f"Completed {meeting_count}/{total_recordings}")
        print(f"{total_downloads} downloads complete to {user_path}")
    print("Program finished.")

if __name__ == '__main__':
    main()



