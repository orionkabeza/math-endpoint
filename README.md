# Math Endpoint

A tiny HTTP API that does math. It uses **only Python's standard library** (no Flask, no Django, nothing to `pip install`). You start it, open a URL in your browser, and it sends back the answer as JSON.

---

## Quick start

```bash
python "math server.py"
```

Then open one of these in your browser:

- http://localhost:5000/add?a=5&b=3 → `{"a": 5, "b": 3, "operation": "addition", "result": 8}`
- http://localhost:5000/subtract?a=10&b=4 → result `6`
- http://localhost:5000/multiply?a=6&b=7 → result `42`
- http://localhost:5000/divide?a=20&b=5 → result `4.0`

Stop the server with `Ctrl + C`.

---

## How a request flows through it

```
Browser asks for  /add?a=5&b=3
        │
        ▼
do_GET runs  ──►  read the path (/add) and the query (a=5, b=3)
        │
        ▼
check a & b exist  ──►  if missing, send error 400 and stop
        │
        ▼
look at the path  ──►  pick add / subtract / multiply / divide
        │              (unknown path → error 404 and stop)
        ▼
do the math  ──►  put answer in a dictionary  ──►  turn into JSON text
        │
        ▼
send 200 OK + the JSON back to the browser
```

---

## Line-by-line explanation

### The imports

```python
from http.server import BaseHTTPRequestHandler, HTTPServer
```
Brings in two built-in tools: `HTTPServer` (the thing that *listens* for browser requests) and `BaseHTTPRequestHandler` (the thing that *responds* to each request). These come free with Python.

```python
from urllib.parse import urlparse, parse_qs
```
Brings in two URL helpers. `urlparse` splits a URL into pieces (path, query, etc.). `parse_qs` turns a query string like `a=5&b=3` into a dictionary.

```python
import json
```
Brings in `json`, used to convert a Python dictionary into a JSON text string to send back.

---

### 1. The Math Functions

```python
def add(a, b):
    return a + b
```
Takes two numbers and returns their sum.

```python
def subtract(a, b):
    return a - b
```
Returns the first number minus the second.

```python
def multiply(a, b):
    return a * b
```
Returns the two numbers multiplied together.

```python
def divide(a, b):
    return a / b
```
Returns the first number divided by the second. (Division by zero is caught in `do_GET` before this runs — see [Error handling](#error-handling).)

---

### 2. The Server Blueprint

```python
class MathAPIHandler(BaseHTTPRequestHandler):
```
Defines our own handler by building on top of Python's `BaseHTTPRequestHandler`. Every time a browser sends a request, the server creates one of these to deal with it.

```python
    def do_GET(self):
```
This method runs automatically for every **GET** request (a normal browser visit). All the logic below lives inside it.

```python
        parsed_path = urlparse(self.path)
```
`self.path` is whatever came after the domain, e.g. `/add?a=5&b=3`. `urlparse` splits it so we can read `.path` (`/add`) and `.query` (`a=5&b=3`) separately.

```python
        if not parsed_path.query:
            self.send_error(400, "Missing query parameters")
            return
```
If there's no query string at all (someone visited `/add` with no `?a=...&b=...`), send back HTTP error **400 Bad Request** and stop here. `return` exits early so nothing else runs.

```python
        query_data = parse_qs(parsed_path.query)
```
Turns the query string `a=5&b=3` into a dictionary: `{'a': ['5'], 'b': ['3']}`. (Each value is a **list**, because a URL could repeat a parameter — that's why we use `[0]` later.)

```python
        if 'a' not in query_data or 'b' not in query_data:
            self.send_error(400, "Missing 'a' or 'b' parameter")
            return
```
Makes sure **both** `a` and `b` were provided. If either is missing, send error **400** and stop.

```python
        try:
            num_a = int(query_data['a'][0])
            num_b = int(query_data['b'][0])
        except ValueError:
            self.send_error(400, "Parameters 'a' and 'b' must be integers")
            return
```
Pulls the values out of the dictionary and converts them from text to whole numbers. `query_data['a']` is `['5']`, so `[0]` grabs `'5'`, and `int(...)` makes it the number `5`. If either value isn't a whole number (e.g. `a=hello`), `int(...)` raises a `ValueError`; we catch it and send back error **400** instead of letting the request crash.

```python
        math_result = None
        operation_name = ""
```
Sets up two empty variables that will be filled in once we know which operation was requested.

---

### 3. The Routing Logic

```python
        if parsed_path.path == '/add':
            math_result = add(num_a, num_b)
            operation_name = 'addition'
```
If the URL path is `/add`, call the `add` function and remember the operation's name.

```python
        elif parsed_path.path == '/subtract':
            math_result = subtract(num_a, num_b)
            operation_name = 'subtraction'
        elif parsed_path.path == '/multiply':
            math_result = multiply(num_a, num_b)
            operation_name = 'multiplication'
        elif parsed_path.path == '/divide':
            if num_b == 0:
                self.send_error(400, "Cannot divide by zero")
                return
            math_result = divide(num_a, num_b)
            operation_name = 'division'
```
Same idea for `/subtract`, `/multiply`, and `/divide` — each path calls its matching function and records its name. The `/divide` path has one extra check: if `b` is `0`, it sends back error **400** and stops, because dividing by zero would otherwise crash the request.

```python
        else:
            self.send_error(404, "Endpoint not found")
            return
```
If the path is none of the four above (e.g. `/banana`), send HTTP error **404 Not Found** and stop.

---

### 4. Build the response

```python
        response_data = {
            'a': num_a,
            'b': num_b,
            'operation': operation_name,
            'result': math_result
        }
```
Packs the inputs, the operation name, and the answer into a dictionary.

```python
        json_string = json.dumps(response_data)
```
Converts that dictionary into a JSON text string, e.g. `{"a": 5, "b": 3, "operation": "addition", "result": 8}`. JSON is the standard format APIs use.

---

### 5. Send it back to the browser

```python
        self.send_response(200)
```
Sends HTTP status **200 OK** — meaning "success".

```python
        self.send_header('Content-type', 'application/json')
```
Tells the browser the reply is JSON, not a web page.

```python
        self.end_headers()
```
Marks the end of the headers; the actual content comes next.

```python
        self.wfile.write(json_string.encode('utf-8'))
```
Writes the JSON back to the browser. `.encode('utf-8')` turns the text into raw bytes, which is what the network actually sends.

---

### 6. Start the Server

```python
if __name__ == '__main__':
```
Only runs the code below when you launch this file directly (e.g. `python "math server.py"`), not when it's imported by another file.

```python
    server_address = ('', 5000)
```
Says "listen on port **5000**, on every network address on this machine" (the empty `''` means all addresses).

```python
    httpd = HTTPServer(server_address, MathAPIHandler)
```
Creates the actual server, telling it to use our `MathAPIHandler` for every request.

```python
    print("Server running on http://localhost:5000 ...")
```
Prints a friendly message so you know it started and where to visit.

```python
    httpd.serve_forever()
```
Starts the server and keeps it running, handling requests forever until you stop it with `Ctrl + C`.

---

## Error handling

The server returns a proper HTTP error (instead of crashing) for these cases:

| Request | Response |
| --- | --- |
| `/add` (no query string) | **400** Missing query parameters |
| `/add?a=5` (missing `b`) | **400** Missing 'a' or 'b' parameter |
| `/add?a=hello&b=3` (not a number) | **400** Parameters 'a' and 'b' must be integers |
| `/divide?a=5&b=0` (divide by zero) | **400** Cannot divide by zero |
| `/banana?a=1&b=2` (unknown path) | **404** Endpoint not found |

## Known limitations

- **Decimals** aren't supported — `int(...)` only accepts whole numbers.
- It handles **GET** requests only.
