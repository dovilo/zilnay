"""Web UI for the Zilnay agent using http.server."""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional

from zilnay.agent.base import Agent
from zilnay.tools.calculator import CalculatorTool
from zilnay.tools.datetime_tool import DateTimeTool
from zilnay.tools.notes import NotesTool


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Zilnay AI Agent Chat</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #1a1a2e;
            color: #eee;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .header {
            background: #16213e;
            padding: 1rem 2rem;
            border-bottom: 1px solid #0f3460;
            text-align: center;
        }
        .header h1 {
            color: #00d4ff;
            font-size: 1.5rem;
        }
        .header p {
            color: #888;
            font-size: 0.85rem;
            margin-top: 0.25rem;
        }
        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        .message {
            max-width: 75%;
            padding: 0.75rem 1rem;
            border-radius: 12px;
            line-height: 1.5;
            word-wrap: break-word;
        }
        .message.user {
            align-self: flex-end;
            background: #0f3460;
            color: #fff;
            border-bottom-right-radius: 4px;
        }
        .message.assistant {
            align-self: flex-start;
            background: #222;
            color: #ddd;
            border-bottom-left-radius: 4px;
        }
        .input-area {
            background: #16213e;
            padding: 1rem 2rem;
            border-top: 1px solid #0f3460;
            display: flex;
            gap: 0.75rem;
        }
        .input-area input {
            flex: 1;
            padding: 0.75rem 1rem;
            border: 1px solid #0f3460;
            border-radius: 8px;
            background: #1a1a2e;
            color: #eee;
            font-size: 1rem;
            outline: none;
        }
        .input-area input:focus {
            border-color: #00d4ff;
        }
        .input-area button {
            padding: 0.75rem 1.5rem;
            border: none;
            border-radius: 8px;
            background: #00d4ff;
            color: #000;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s;
        }
        .input-area button:hover {
            background: #00b8e6;
        }
        .input-area button:disabled {
            background: #555;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Zilnay AI Agent</h1>
        <p>A modular AI chat agent with tools</p>
    </div>
    <div class="chat-container" id="chat"></div>
    <div class="input-area">
        <input type="text" id="input" placeholder="Type a message..." autocomplete="off" />
        <button id="send" onclick="sendMessage()">Send</button>
    </div>
    <script>
        const chat = document.getElementById('chat');
        const input = document.getElementById('input');
        const sendBtn = document.getElementById('send');

        input.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !sendBtn.disabled) sendMessage();
        });

        function addMessage(text, role) {
            const div = document.createElement('div');
            div.className = 'message ' + role;
            div.textContent = text;
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
        }

        async function sendMessage() {
            const text = input.value.trim();
            if (!text) return;
            input.value = '';
            addMessage(text, 'user');
            sendBtn.disabled = true;

            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message: text})
                });
                const data = await res.json();
                addMessage(data.response, 'assistant');
            } catch (err) {
                addMessage('Error: Could not reach the server.', 'assistant');
            }
            sendBtn.disabled = false;
            input.focus();
        }

        // Welcome message
        addMessage('Hello! I am Zilnay. How can I help you today?', 'assistant');
    </script>
</body>
</html>
"""


def _create_agent() -> Agent:
    """Create and configure an agent with default tools."""
    agent = Agent()
    agent.register_tool(CalculatorTool())
    agent.register_tool(DateTimeTool())
    agent.register_tool(NotesTool())
    return agent


# Module-level agent instance for the web server
_agent: Optional[Agent] = None


def _get_agent() -> Agent:
    """Get or create the shared agent instance."""
    global _agent
    if _agent is None:
        _agent = _create_agent()
    return _agent


class ChatHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the chat web interface."""

    def do_GET(self):
        """Serve the HTML chat page."""
        if self.path == "/" or self.path == "":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Not Found")

    def do_POST(self):
        """Handle chat API requests."""
        if self.path == "/api/chat":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)

            try:
                data = json.loads(body.decode("utf-8"))
                message = data.get("message", "")
                agent = _get_agent()
                response = agent.process_message(message)

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(
                    json.dumps({"response": response}).encode("utf-8")
                )
            except (json.JSONDecodeError, KeyError) as e:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(
                    json.dumps({"error": str(e)}).encode("utf-8")
                )
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Not Found")

    def log_message(self, format, *args):
        """Suppress default logging to keep output clean."""
        pass


def run_web(port: int = 8080):
    """Run the web chat server."""
    server = HTTPServer(("", port), ChatHandler)
    print(f"Zilnay Web UI running at http://localhost:{port}")
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
