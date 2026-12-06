# Project tasks

- [ ] Fix the duplicate-looking authorization link output when the browser
  fails to open in WSL (you can see this issue after deleting the token.json file and running the script). How should users open the link if automatic launch
  isn't available?
- [ ] Review the permissions each API operation needs and request only the
  necessary scopes (you can see the scopes in the SCOPES list in the script). Consider whether permanent deletion is needed.
- [ ] Investigate how to simplify or automate the README setup steps. Which
  steps can the program handle, and which require the user to configure or
  authorize their Google account?
