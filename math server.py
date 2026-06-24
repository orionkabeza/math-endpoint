from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json

# 1. The Math Functions
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    return a / b

# 2. The Server Blueprint
class MathAPIHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        # Check if there is a query string before trying to parse it
        if not parsed_path.query:
            self.send_error(400, "Missing query parameters")
            return

        query_data = parse_qs(parsed_path.query)

        # Ensure both 'a' and 'b' are provided
        if 'a' not in query_data or 'b' not in query_data:
            self.send_error(400, "Missing 'a' or 'b' parameter")
            return

        # Convert the inputs to numbers, rejecting anything that isn't one
        try:
            num_a = int(query_data['a'][0])
            num_b = int(query_data['b'][0])
        except ValueError:
            self.send_error(400, "Parameters 'a' and 'b' must be integers")
            return

        math_result = None
        operation_name = ""

        # 3. The Routing Logic
        if parsed_path.path == '/add':
            math_result = add(num_a, num_b)
            operation_name = 'addition'
        elif parsed_path.path == '/subtract':
            math_result = subtract(num_a, num_b)
            operation_name = 'subtraction'
        elif parsed_path.path == '/multiply':
            math_result = multiply(num_a, num_b)
            operation_name = 'multiplication'
        elif parsed_path.path == '/divide':
            # Guard against division by zero before it crashes the request
            if num_b == 0:
                self.send_error(400, "Cannot divide by zero")
                return
            math_result = divide(num_a, num_b)
            operation_name = 'division'
        else:
            self.send_error(404, "Endpoint not found")
            return

        # 4. Build the dictionary and convert to JSON
        response_data = {
            'a': num_a,
            'b': num_b,
            'operation': operation_name,
            'result': math_result
        }
        json_string = json.dumps(response_data)

        # 5. Send it back to the browser
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json_string.encode('utf-8'))

# 6. Start the Server
if __name__ == '__main__':
    server_address = ('', 5000)
    httpd = HTTPServer(server_address, MathAPIHandler)
    print("Server running on http://localhost:5000 ...")
    httpd.serve_forever()
