import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json
#from email.utils import parseaddr //legacy library, but more forgiving
#from email import message_from_string
#from email.policy import default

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

def check_profile(creds):
    try:
          # Call the Gmail API
          service = build("gmail", "v1", credentials=creds)
          user_profile = service.users().getProfile(userId="me").execute()
          print(f"User profile details:{user_profile}")
      
    except HttpError as error:
      # TODO(developer) - Handle errors from gmail API.
      print(f"An error occurred: {error}")

def check_last_domain(email):
    # Matches from the last @ to the end of the string
    if re.search(r'@[^@]*$', email):
        return True
    return False
    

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
  #check_profile(creds)
  try:
        # Call the Gmail API
        service = build("gmail", "v1", credentials=creds)
        list_request = service.users().messages().list(userId="me", maxResults=50)
        counter = 0
        #msg_limiter = 0
        From = []
        x_domains = []
        domain_counts = {}

        while list_request:
          print(f"============ Page:{counter+1}==============")
          x_domains.clear()
          list_response = list_request.execute()
          for message in list_response["messages"]:  #looping through each message dictionary in the messages list
            msg_id = message["id"]
            get_request = service.users().messages().get(userId="me", id=msg_id, format="metadata", metadataHeaders="From")
            get_response = get_request.execute()
            #if "From" in get_response:
            #print(f"get response: {get_response}")
            payload = get_response.get("payload", {})
            headers = payload.get("headers", [])
            if not headers:
               continue
            msg_from = headers[0].get("value", "")

            if "@" not in msg_from:
               continue
            #print(msg_from)
            #with open("msg_from.txt", "a") as file:
            #  file.write(f"{msg_from}\n")
            msg_kbs = get_response["sizeEstimate"]/1000
            
            #print(f"Estimated size: {msg_kbs} KBs ||| Message From: {msg_from}")
            ugly_domain = msg_from[msg_from.rfind("@") + 1:]
            x_domains.append(ugly_domain.strip().rstrip(">").lower())
            #print(ugly_domain)
            
            #msg_limiter += 1  
            #if msg_limiter > 50: break
            
            #print(message["id"])
          list_request = service.users().messages().list_next(list_request, list_response)
          #print(list_response)
          #print(ugly_domain)
          for domain in x_domains:
            if domain in domain_counts:
                domain_counts[domain] += 1
            else:
                domain_counts[domain] = 1

          with open("domain_counts.json", "w") as file:
            json.dump(domain_counts, file, indent=2)

          print(domain_counts)
            #print(f"domain: {domain} || counter: {domain_counter}")
          print(f"============ Page:{counter+1}==============")
          counter += 1
          





        #print(f"Printing object type in results variable: {type(results["messages"])}")
        #print(f"Counting elements in messages list: {len(results["messages"])}")
        #print(results["nextPageToken"])

        #for message in results["messages"]:   
        #payload = service.users().messages().get(userId="me", id="1a2477f8a8f0bebd").execute()
        #print((payload["payload"]["headers"]))
        
        

        
        #Keys in results: dict_keys(['messages', 'nextPageToken', 'resultSizeEstimate'])
  except HttpError as error:
        # TODO(developer) - Handle errors from gmail API.
        print(f"An error occurred: {error}")


### NEXT, FIX THE COUNT!!!!
# Create a dict, list, or tuple (or a combination of them) to log/count where each message comes from (probably domain best is best, but check with copilot)
# Then once you have the data sort from most msgs recieved to least received
# Finally, keep only the top 20 from that dict and present the data in the console. Check with copilot on the next crossroad
##

if __name__ == "__main__":
  main()