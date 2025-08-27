# Zoom Meeting Recordings Downloader

## About
This program is used to download meeting recordings locally for users from Zoom. When Zoom users save their recordings, they are stored in the Zoom Cloud and can be retrieved through the Zoom API. It is a command line application, requiring user input for certain options necessary for the program to complete. 

Once the set up is finished, the program will download the meeting recordings of the specified user emails into an organized directory structure. 

## How to use
This program uses the [Zoom API](https://developers.zoom.us/docs/api/) to find the users of interest and download their recordings. 

To access the API, I used [Server-to-Server OAuth](https://developers.zoom.us/docs/internal-apps/s2s-oauth/#get-app-credentials). After setting up the application in Zoom Marketplace, the account ID, client ID, and client secret should be available; these will need to be hard-coded into the program or assigned to environment variables (set in tools.py). 

These credentials are used to generate an access token that will be used to authenticate all Zoom API requests. The token is only valid for a certain amount of time. 

| :exclamation: The token is obtained through tools.get_token(). The function prints the token to the console. Currently, when trying to assign the token and using it through Python, the token is not seen as valid (potentially an encoding issue?). The work around is to regenerate the token each time it expires and hard code it as tools.API_KEY. |
|----------------------------------------------|

Once a valid token is assigned, we can begin interacting with the Zoom API for our particular domain. 

The users that the program aims to download the meetings from are specified in the users list in main.py.

The process is as follows:
1. Gather all Zoom users (API request)
2. Filter to those specificed in get_users list
3. For each user, gather all meeting data
    a. Specify the date range for each (user input)
    b. Get all user meetings within that time frame
    c. For each user meeting
        i. Get all meeting recordings
        ii. Add relevant data to user list 
4. For each user (now with all needed data)
    a. Create a directory for the user
    b. For each user meeting
        i. Create a directory for the meeting
        ii. Save all recordings to the directory

After the program completes, the base directory will be populated with folders for each user queried. Each user directory will contain all their meetings within the specified time; it will be named after the date the meeting occurred. Each meeting will have recording files, which can be in the format MP4, MPa, JSON, or VTT. 