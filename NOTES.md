# Python Google API client notes

These are useful starting points, not a complete list of every method in
`googleapiclient`. Available resource methods depend on the API and version.

## Why isn't `.execute()` in the Gmail REST reference?

The [Gmail REST reference](https://developers.google.com/workspace/gmail/api/reference/rest)
describes operations exposed by Google's server, such as listing messages.
`googleapiclient` is a Python wrapper around those operations. It creates
objects and adds helpers for constructing and sending requests.

Think of the flow as: **build a service -> choose a resource -> prepare a
request -> execute it -> inspect the response**. Preparing a Gmail request
doesn't send it; `.execute()` does.

## Client-library helpers by category

### Service setup and cleanup

| Helper | Where to find it | What it does |
| --- | --- | --- |
| `build()` | `googleapiclient.discovery` | Creates a service object for an API and version, using credentials you provide. |
| `.close()` | A service or resource object | Closes its underlying HTTP connections. |

### Individual requests

| Helper | Where to find it | What it does |
| --- | --- | --- |
| `.execute()` | A request returned by an API operation | Sends the request and returns the decoded response. Many Gmail responses are dictionaries, but the result depends on the operation. HTTP errors raise `HttpError`. |
| `num_retries` | An optional `.execute()` argument | Sets the number of retries for supported transient failures, using randomized exponential backoff. The default is zero retries. Be careful retrying operations that change data: consider what happens if a request succeeds but its response is lost. |
| `.add_response_callback()` | An HTTP request | Registers a callback for the response headers; useful for lower-level debugging. Avoid logging sensitive headers. |

### Pagination

| Helper | Where to find it | What it does |
| --- | --- | --- |
| `.list_next()` | Some paginated resources, including Gmail messages | Takes the previous request and response and returns a request for the next page, or `None` when there are no more pages. Execute each returned request to get its response. |

### Batch requests

| Helper | Where to find it | What it does |
| --- | --- | --- |
| `.new_batch_http_request()` | The root service object | Creates a batch to send multiple independent requests together. |
| `.add()` | A batch object | Adds a request to the batch. A callback can receive its request ID, response, and exception. |
| `.execute()` | A batch object | Sends the batch and invokes callbacks for individual results. Check each result: an individual request can fail even when the batch is sent successfully. |

There are two `.execute()` entries because they belong to different object
types. `HttpRequest.execute()` sends one request and returns its response;
`BatchHttpRequest.execute()` sends a group and delivers individual results
through callbacks. They share a name, but they aren't the same method.
The `num_retries` option above applies to the individual request method, not
the batch method.

### Media transfers

| Helper | Where to find it | What it does |
| --- | --- | --- |
| `.next_chunk()` | A resumable upload request | Advances a supported resumable media upload one chunk at a time; it can report progress. This is different from getting the next page of messages. |

`googleapiclient.http` also provides media helpers such as `MediaFileUpload`
and `MediaIoBaseDownload` for APIs and operations that support media transfer.
Their `next_chunk()` behavior is for transferring bytes, not pagination.

### Pagination hint

Gmail's message list can return a page of message IDs and a `nextPageToken`;
it does not necessarily return every match at once. `list_next()` handles
building the next request from the previous request and response. If you ask
for a partial response with `fields`, include `nextPageToken` when you need
subsequent pages.

### Batching hint

Client-library batching is different from Gmail's `batchDelete` and
`batchModify` operations: those are Gmail API methods for acting on multiple
message IDs. A client batch groups individual API requests. Gmail limits a
batch to 100 calls and recommends no more than 50 to reduce rate limiting.
Each call still counts toward usage limits, and calls may execute out of
order. Don't batch operations that depend on each other.

## Other helpful things to recognize

- **`HttpError`** lives in `googleapiclient.errors`. It represents an HTTP
  error returned by an API. Transport errors are a separate possibility.
- **`.get()` on a response dictionary** is a built-in Python dictionary method,
  not a Gmail or `googleapiclient` method. It can supply a default when a key
  is absent. This is different from Gmail's `messages().get()`, which prepares
  a request for one message.
- **`fields`** is an API request parameter, not a Python-only method. It
  requests only selected response fields, reducing unnecessary data transfer.
- **Authentication helpers** such as `InstalledAppFlow.run_local_server()`
  and `Credentials.refresh()` come from the separate Google authentication
  libraries, not from `googleapiclient`.

## References

- [Gmail Python client: message methods](https://googleapis.github.io/google-api-python-client/docs/dyn/gmail_v1.users.messages.html)
- [Client-library pagination guide](https://googleapis.github.io/google-api-python-client/docs/pagination.html)
- [Client-library batching guide](https://googleapis.github.io/google-api-python-client/docs/batch.html)
- [Gmail batch request limits](https://developers.google.com/workspace/gmail/api/guides/batch)
- [Client-library HTTP classes](https://googleapis.github.io/google-api-python-client/docs/epy/googleapiclient.http-module.html)
- [Gmail partial responses](https://developers.google.com/workspace/gmail/api/guides/performance#partial-response)
