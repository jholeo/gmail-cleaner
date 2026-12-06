## Gmail Cleaner

Easy script to clean up your gmail. Very handy when you have the free plan

## Gmail API setup

> **Warning:** Running the current script permanently deletes up to two inbox
> messages matching `nextdoor`. This is not a read-only connection test; deleted
> messages cannot be recovered from Trash.

You need Python 3, pip or uv, and a Google account with Gmail enabled.

1. **Create a Google Cloud project.** Open the
   [Google Cloud Console](https://console.cloud.google.com/) and create or
   select a project.
2. **Enable the APIs.** In **APIs & Services > Library**, enable both the
   **Gmail API** and the **Google Drive API**. The script uses Drive to check
   your account's storage quota.
3. **Configure consent.** In the Cloud Console, make sure your project is
   selected, then open
   [Google Auth platform > Branding](https://console.cloud.google.com/auth/branding).
   Enter an app name, support email, and developer contact email, then save.
   If prompted to configure the platform first, click **Get started** and
   follow the setup screens.

   Open [Audience](https://console.cloud.google.com/auth/audience) to review
   the audience settings. A personal Google account uses an **External**
   audience; if prompted to select one during initial setup, choose it there.
   If the app is in **Testing** (You can start by using Testing), find **Test users**, click **Add users**, and
   add the Google account you will use to sign in. Save your changes.
4. **Create desktop credentials.** Open
   [Google Auth platform > Clients](https://console.cloud.google.com/auth/clients)
   and click **Create client**. On the form:

   - Set **Application type** to **Desktop app**.
   - Enter a **Name** for the client, such as `Gmail Cleaner`.
   - Leave **Use this client for an AI-powered agent** unchecked.

   Click **Create**, then download the client's JSON file. Rename it
   `credentials.json` and put it in this project folder.
5. **Install the Python dependencies.** From the project folder, choose one
   of the following options to create and activate a virtual environment and
   install the Google client libraries.

   Using **pip**:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   python3 -m pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
   ```

   Using **uv** ([installation instructions](https://docs.astral.sh/uv/getting-started/installation/)):

   ```sh
   uv venv .venv
   source .venv/bin/activate
   uv pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
   ```

   These commands are for Linux, macOS, or WSL.
6. **Authorize and run.** After reviewing the deletion warning above, run
   `python3 cleaner.py` from the project folder. On the first run, sign in
   through the browser and grant the requested permissions. The script saves
   authorization information in `token.json` for later runs.

The script currently requests Drive read-only access, Gmail modify access, and
full Gmail access. Full Gmail access includes permanent deletion. If you change
the requested scopes, delete `token.json` and authorize again. Apps in testing
may also need to be reauthorized when their refresh token expires.

Keep `credentials.json` and `token.json` private. Both are listed in
`.gitignore`; do not share or commit them.

For more details, see Google's
[Gmail API Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python).


## Motivation
Keeping storage actually needed and getting rid of irelevant emails


## Future Ideas
Extend functionality to onedrive
Experiment with tagging helper feature to manage storage better in the long run
