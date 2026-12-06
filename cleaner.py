import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = [
          #"https://www.googleapis.com/auth/gmail.readonly",
          "https://www.googleapis.com/auth/drive.readonly",
          "https://www.googleapis.com/auth/gmail.modify",
          "https://mail.google.com/"
         ]


def check_storage(creds):
   try:
        # Authenticate and build the service (assumes valid credentials)
        service = build("drive", "v3", credentials=creds)
        # Fetch the 'about' resource fields
        about_info = service.about().get(fields="storageQuota").execute()
        quota = about_info.get("storageQuota", {})

        limit = int(quota.get("limit", 0))
        usage = int(quota.get("usage", 0))
        storage_left = limit - usage

        print(f"Total Limit: {limit / (1024**3):.2f} GB")
        print(f"Total Used: {usage / (1024**3):.2f} GB")
        print(f"Storage Left: {storage_left / (1024**3):.2f} GB")
              
   except HttpError as error:
        # TODO(developer) - Handle errors from gmail API.
        print(f"An error occurred: {error}")

def check_labels(creds):
  try:
      # Call the Gmail API
      service = build("gmail", "v1", credentials=creds)
      results = service.users().labels().list(userId="me").execute()
      labels = results.get("labels", [])
  
      if not labels:
        print("No labels found.")
        return
      print("================= Labels =======================")
      for label in labels:
        print(label["name"])
      print("================= Labels END  =================")
  
  except HttpError as error:
    # TODO(developer) - Handle errors from gmail API.
    print(f"An error occurred: {error}")

def delete_msgs(creds):
  try:
      # Call the Gmail API
      service = build("gmail", "v1", credentials=creds)
      results = (
          service.users().messages().list(userId="me", labelIds=["INBOX"], maxResults=2, q="nextdoor").execute()
      )
      messages = results.get("messages", [])
  
      if not messages:
          print("No messages found.")
          return
      msg_ids = []
  
      print("Messages moved to trash:")
      for message in messages:
          print(f'Message ID: {message["id"]}')
          msg = (
              service.users().messages().get(userId="me", id=message["id"]).execute()
          )
          service.users().messages().trash(userId="me", id=message["id"]).execute()
          print(f'  Subject: {msg["snippet"]}')
          msg_ids.append(message["id"])
  
      service.users().messages().batchDelete(userId="me", body={"ids":msg_ids}).execute()
      #service.users().messages().delete(userId="me", id="xxxxxxxx").execute
  
  except HttpError as error:
      # TODO(developer) - Handle errors from gmail API.
      print(f"An error occurred: {error}")
  

def main():
  """Shows basic usage of the Gmail API.
  Lists the user's Gmail labels.
  """
  creds = None
  # The file token.json stores the user's access and refresh tokens, and is
  # created automatically when the authorization flow completes for the first
  # time.
  if os.path.exists("token.json"):
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
  # If there are no (valid) credentials available, let the user log in.
  if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          "credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("token.json", "w") as token:
      token.write(creds.to_json())

  print("================= Storage before================= ")
  #check_storage(creds)
  #check_labels(creds)
  #delete_msgs(creds)
  print("================= Storage after =================")
  
  #check_storage(creds)
  try:
        # Call the Gmail API
        service = build("gmail", "v1", credentials=creds)
        results = (
            service.users().messages().list(userId="me", q="team@mail.kodekloud.com").execute()
        )
        print(f"Printing object type in results variable: {type(results["messages"][0])}")
        print(results["messages"][2])

        #for message in results["messages"]:   
        payload = service.users().messages().get(userId="me", id="1a2477f8a8f0bebd").execute()
        print((payload["payload"]["headers"]))
           
  except HttpError as error:
        # TODO(developer) - Handle errors from gmail API.
        print(f"An error occurred: {error}")


### NEXT
#work on collecting all message IDs, so I can count and loop through how many emails from sender I receive

if __name__ == "__main__":
  main()