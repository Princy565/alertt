"""
app.py
------
A very lightweight Python backend for the Contact Form project.

Why this approach?
- We use Python's built-in `http.server` module instead of a framework
  like Flask or Django. This means NO extra installation (pip install)
  is required — it works with just a standard Python installation.
- This single file:
    1. Serves the frontend files (index.html, style.css, script.js)
       so you can open everything from one place: http://localhost:8000/
    2. Provides a POST endpoint at /submit that receives the contact
       form data, prints it, and saves it to contact_data.txt.

How to run:
    python app.py

Then open your browser at:
    http://localhost:8000/
"""

# --- Imports (all from Python's standard library, nothing extra to install) ---
from http.server import BaseHTTPRequestHandler, HTTPServer  # to build the web server
import json                                                  # to parse/create JSON data
from datetime import datetime                                # to timestamp each submission
import os                                                     # to help locate files on disk

# The port our server will run on
PORT = 8000

# The folder where this script lives — used so the server can find
# index.html, style.css, and script.js no matter where you run it from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# The file where all contact form submissions will be saved
DATA_FILE = os.path.join(BASE_DIR, "contact_data.txt")


class ContactFormHandler(BaseHTTPRequestHandler):
    """
    This class defines how our server responds to different types of
    HTTP requests (GET for loading pages, POST for form submissions).
    """

    # ----------------------------------------------------------------
    # Helper method: send the standard CORS + JSON headers.
    # CORS headers let the browser's JavaScript (fetch) talk to this
    # server even during local development.
    # ----------------------------------------------------------------
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    # ----------------------------------------------------------------
    # Handles preflight requests that browsers send automatically
    # before a POST with JSON content. We just need to respond OK.
    # ----------------------------------------------------------------
    def do_OPTIONS(self):
        self.send_response(204)  # 204 = No Content, request approved
        self._send_cors_headers()
        self.end_headers()

    # ----------------------------------------------------------------
    # Handles GET requests — used to serve our frontend files
    # (index.html, style.css, script.js) so the whole project can run
    # from a single server at http://localhost:8000/
    # ----------------------------------------------------------------
    def do_GET(self):
        # Default to index.html when someone visits the root URL "/"
        requested_path = self.path.lstrip("/")
        if requested_path == "":
            requested_path = "index.html"

        file_path = os.path.join(BASE_DIR, requested_path)

        # Only allow serving files that actually exist inside our project folder
        if os.path.isfile(file_path):
            # Figure out the correct content type based on the file extension
            if file_path.endswith(".html"):
                content_type = "text/html"
            elif file_path.endswith(".css"):
                content_type = "text/css"
            elif file_path.endswith(".js"):
                content_type = "application/javascript"
            else:
                content_type = "application/octet-stream"

            with open(file_path, "rb") as f:
                content = f.read()

            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(content)
        else:
            # File not found
            self.send_response(404)
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(b"404 Not Found")

    # ----------------------------------------------------------------
    # Handles POST requests — this is where the contact form data
    # actually arrives from script.js.
    # ----------------------------------------------------------------
    def do_POST(self):
        if self.path == "/submit":
            # 1. Read the incoming raw data based on its declared length
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length)

            try:
                # 2. Parse the JSON body sent by script.js into a Python dict
                data = json.loads(raw_body.decode("utf-8"))

                name = data.get("name", "").strip()
                email = data.get("email", "").strip()
                message = data.get("message", "").strip()

                # 3. Basic backend-side validation (in addition to the
                #    frontend validation) so we never save empty/broken data.
                if not name or not email or not message:
                    raise ValueError("Missing required fields.")

                # 4. Print the received data in the terminal, as required.
                print("\n--- New Contact Form Submission ---")
                print(f"Name:    {name}")
                print(f"Email:   {email}")
                print(f"Message: {message}")
                print("------------------------------------\n")

                # 5. Save the data to contact_data.txt with a timestamp.
                #    "a" mode appends to the file instead of overwriting it,
                #    so every submission gets added to the bottom.
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open(DATA_FILE, "a", encoding="utf-8") as f:
                    f.write(f"Date: {timestamp}\n")
                    f.write(f"Name: {name}\n")
                    f.write(f"Email: {email}\n")
                    f.write(f"Message: {message}\n")
                    f.write("-" * 40 + "\n")

                # 6. Send a success response back to script.js
                response_data = {
                    "status": "success",
                    "message": "Form data received and saved successfully."
                }
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps(response_data).encode("utf-8"))

            except (ValueError, json.JSONDecodeError) as e:
                # If something is wrong with the data, respond with an error
                error_response = {"status": "error", "message": str(e)}
                self.send_response(400)  # 400 = Bad Request
                self.send_header("Content-Type", "application/json")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps(error_response).encode("utf-8"))
        else:
            # Any POST to a path other than /submit is not supported
            self.send_response(404)
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(b"404 Not Found")

    # ----------------------------------------------------------------
    # Silence the default verbose logging (optional).
    # Comment this method out if you want to see every request logged.
    # ----------------------------------------------------------------
    # def log_message(self, format, *args):
    #     pass


def run_server():
    """Starts the lightweight HTTP server and keeps it running."""
    server_address = ("", PORT)
    httpd = HTTPServer(server_address, ContactFormHandler)
    print(f"Server running at http://localhost:{PORT}/")
    print("Press CTRL+C to stop the server.\n")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()


# This makes sure the server only runs when this file is executed directly
# (not when it's imported somewhere else).
if __name__ == "__main__":
    run_server()
