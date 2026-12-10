# Project tasks

## Analyzer core

- [x] Sanitize extracted domains (strip whitespace, remove trailing `>`,
  lowercase) and handle missing `From` headers safely.
- [ ] Remove the 1-page / 50-message test caps, handle pagination until
  `list_next()` returns `None`, and filter `INBOX` if intended.
- [ ] Sort `domain_counts` from highest to lowest and display the top 10–20
  senders in the console.

## Polish & submission

- [ ] Fix the duplicate-looking authorization link output when the browser
  fails to open in WSL (visible after deleting `token.json` and running the
  script). How should users open the link if automatic launch isn't available?
- [ ] Review the permissions each API operation needs and request only the
  necessary read-only scopes in `SCOPES` (then delete `token.json` to
  reauthorize).
- [ ] Update `README.md` to match the read-only analyzer scope, and investigate
  how to simplify or automate the setup steps for users.
