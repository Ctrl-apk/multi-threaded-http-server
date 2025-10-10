#!/usr/bin/env python3
"""
Multi-threaded HTTP Server with Socket Programming
Author: Student Implementation
Date: October 2025
"""

import socket
import threading
import os
import json
import time
import hashlib
from datetime import datetime
from pathlib import Path
from email.utils import formatdate
from urllib.parse import unquote
import queue
import sys

class ThreadPool:
    """Manages a pool of worker threads for handling client connections"""
    
    def __init__(self, max_threads=10):
        self.max_threads = max_threads
        self.connection_queue = queue.Queue()
        self.active_threads = 0
        self.lock = threading.Lock()
        self.threads = []
        
        # Start worker threads
        for i in range(max_threads):
            thread = threading.Thread(target=self._worker, daemon=True, name=f"Thread-{i+1}")
            thread.start()
            self.threads.append(thread)
    
    def _worker(self):
        """Worker thread that processes connections from the queue"""
        while True:
            try:
                client_socket, client_address, server = self.connection_queue.get(timeout=1)
                with self.lock:
                    self.active_threads += 1
                
                thread_name = threading.current_thread().name
                log(f"[{thread_name}] Connection dequeued, processing client {client_address}")
                
                try:
                    server.handle_client(client_socket, client_address, thread_name)
                finally:
                    with self.lock:
                        self.active_threads -= 1
                    self.connection_queue.task_done()
                    
            except queue.Empty:
                continue
            except Exception as e:
                log(f"Worker thread error: {e}")
                with self.lock:
                    self.active_threads -= 1
    
    def submit(self, client_socket, client_address, server):
        """Submit a new connection to the thread pool"""
        with self.lock:
            queue_size = self.connection_queue.qsize()
            if queue_size > 0:
                log(f"Warning: Thread pool saturated, queuing connection (queue size: {queue_size})")
        
        self.connection_queue.put((client_socket, client_address, server))
    
    def get_status(self):
        """Get current thread pool status"""
        with self.lock:
            return f"{self.active_threads}/{self.max_threads} active"


def log(message):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")


class HTTPServer:
    """Multi-threaded HTTP Server implementation"""
    
    def __init__(self, host='127.0.0.1', port=8080, max_threads=10):
        self.host = host
        self.port = port
        self.max_threads = max_threads
        self.resources_dir = Path('resources')
        self.uploads_dir = self.resources_dir / 'uploads'
        
        # Create directories if they don't exist
        self.resources_dir.mkdir(exist_ok=True)
        self.uploads_dir.mkdir(exist_ok=True)
        
        # Initialize thread pool
        self.thread_pool = ThreadPool(max_threads)
        
        # Connection settings
        self.timeout = 30
        self.max_requests_per_connection = 100
        
    def start(self):
        """Start the HTTP server"""
        # Create socket
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(50)
            
            log(f"HTTP Server started on http://{self.host}:{self.port}")
            log(f"Thread pool size: {self.max_threads}")
            log(f"Serving files from '{self.resources_dir}' directory")
            log("Press Ctrl+C to stop the server")
            
            while True:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    log(f"Connection from {client_address[0]}:{client_address[1]}")
                    
                    # Submit to thread pool
                    self.thread_pool.submit(client_socket, client_address, self)
                    
                    # Log thread pool status periodically
                    if threading.active_count() % 5 == 0:
                        log(f"Thread pool status: {self.thread_pool.get_status()}")
                        
                except KeyboardInterrupt:
                    log("Server shutting down...")
                    break
                except Exception as e:
                    log(f"Error accepting connection: {e}")
                    
        finally:
            self.server_socket.close()
            log("Server stopped")
    
    def handle_client(self, client_socket, client_address, thread_name):
        """Handle client connection with keep-alive support"""
        client_socket.settimeout(self.timeout)
        request_count = 0
        
        try:
            while request_count < self.max_requests_per_connection:
                try:
                    # Receive request
                    request_data = b""
                    while True:
                        chunk = client_socket.recv(8192)
                        if not chunk:
                            return
                        request_data += chunk
                        if b"\r\n\r\n" in request_data:
                            break
                    
                    if not request_data:
                        break
                    
                    request_count += 1
                    
                    # Parse and handle request
                    response, keep_alive = self.handle_request(request_data, thread_name)
                    
                    # Send response
                    client_socket.sendall(response)
                    
                    # Check if connection should be closed
                    if not keep_alive:
                        log(f"[{thread_name}] Connection: close")
                        break
                    else:
                        log(f"[{thread_name}] Connection: keep-alive (request {request_count}/{self.max_requests_per_connection})")
                        
                except socket.timeout:
                    log(f"[{thread_name}] Connection timeout")
                    break
                except Exception as e:
                    log(f"[{thread_name}] Error handling request: {e}")
                    break
                    
        finally:
            client_socket.close()
            log(f"[{thread_name}] Connection closed")
    
    def handle_request(self, request_data, thread_name):
        """Parse and handle HTTP request"""
        try:
            request_text = request_data.decode('utf-8', errors='ignore')
            lines = request_text.split('\r\n')
            
            # Parse request line
            request_line = lines[0]
            parts = request_line.split(' ')
            if len(parts) != 3:
                return self.build_error_response(400, "Bad Request"), False
            
            method, path, http_version = parts
            log(f"[{thread_name}] Request: {method} {path} {http_version}")
            
            # Parse headers
            headers = {}
            body_start = 0
            for i, line in enumerate(lines[1:], 1):
                if line == '':
                    body_start = i + 1
                    break
                if ':' in line:
                    key, value = line.split(':', 1)
                    headers[key.strip().lower()] = value.strip()
            
            # Validate Host header
            if 'host' not in headers:
                log(f"[{thread_name}] Missing Host header")
                return self.build_error_response(400, "Bad Request - Missing Host header"), False
            
            host_header = headers['host']
            valid_hosts = [f"{self.host}:{self.port}", f"localhost:{self.port}", 
                          self.host, "localhost"]
            
            if host_header not in valid_hosts:
                log(f"[{thread_name}] Host validation: {host_header} ✗ (forbidden)")
                log(f"[{thread_name}] Security violation: Host header mismatch")
                return self.build_error_response(403, "Forbidden - Host mismatch"), False
            
            log(f"[{thread_name}] Host validation: {host_header} ✓")
            
            # Determine keep-alive
            connection_header = headers.get('connection', '').lower()
            if http_version == 'HTTP/1.1':
                keep_alive = connection_header != 'close'
            else:
                keep_alive = connection_header == 'keep-alive'
            
            # Handle different methods
            if method == 'GET':
                response = self.handle_get(path, thread_name)
            elif method == 'POST':
                body = '\r\n'.join(lines[body_start:])
                response = self.handle_post(path, headers, body, thread_name)
            else:
                log(f"[{thread_name}] Method not allowed: {method}")
                return self.build_error_response(405, "Method Not Allowed"), False
            
            # Add connection header to response
            if keep_alive:
                response = response.replace(
                    b"Connection: close",
                    f"Connection: keep-alive\r\nKeep-Alive: timeout={self.timeout}, max={self.max_requests_per_connection}".encode()
                )
            
            return response, keep_alive
            
        except Exception as e:
            log(f"[{thread_name}] Error parsing request: {e}")
            return self.build_error_response(500, "Internal Server Error"), False
    
    def handle_get(self, path, thread_name):
        """Handle GET requests with binary and text file support"""
        try:
            # Security: prevent path traversal
            if '..' in path or path.startswith('//') or '\\' in path:
                log(f"[{thread_name}] Forbidden path traversal attempt: {path}")
                return self.build_error_response(403, "Forbidden - Path traversal attempt")

            # Default file for root
            if path == '/':
                path = '/index.html'

            file_path = self.resources_dir / path.lstrip('/')

            if not file_path.exists():
                log(f"[{thread_name}] File not found: {file_path}")
                return self.build_error_response(404, "Not Found")

            # Validate allowed file types
            ext = file_path.suffix.lower()
            valid_types = {
                '.html': 'text/html; charset=utf-8',
                '.txt': 'application/octet-stream',
                '.png': 'application/octet-stream',
                '.jpg': 'application/octet-stream',
                '.jpeg': 'application/octet-stream'
            }

            if ext not in valid_types:
                log(f"[{thread_name}] Unsupported media type: {ext}")
                return self.build_error_response(415, "Unsupported Media Type")

            content_type = valid_types[ext]
            is_binary = ext in ['.png', '.jpg', '.jpeg', '.txt']

            # Read in chunks
            mode = 'rb' if is_binary else 'r'
            encoding = None if is_binary else 'utf-8'
            buffer_size = 4096
            body = b''

            with open(file_path, mode, encoding=encoding) as f:
                while True:
                    chunk = f.read(buffer_size)
                    if not chunk:
                        break
                    if not is_binary:
                        chunk = chunk.encode('utf-8')
                    body += chunk

            headers = (
                f"HTTP/1.1 200 OK\r\n"
                f"Content-Type: {content_type}\r\n"
                f"Content-Length: {len(body)}\r\n"
                f"Date: {formatdate(timeval=None, localtime=False, usegmt=True)}\r\n"
                f"Server: Multi-threaded HTTP Server\r\n"
                f"Connection: close\r\n"
            )

            # Add Content-Disposition for binary files
            if is_binary:
                headers += f"Content-Disposition: attachment; filename=\"{file_path.name}\"\r\n"

            headers += "\r\n"
            log(f"[{thread_name}] Sending file: {file_path.name} ({len(body)} bytes)")
            return headers.encode() + body

        except Exception as e:
            log(f"[{thread_name}] Error in handle_get: {e}")
            return self.build_error_response(500, "Internal Server Error")
    
    def handle_post(self, path, headers, body, thread_name):
        """Handle POST requests"""
        # Check Content-Type
        content_type = headers.get('content-type', '')
        if 'application/json' not in content_type:
            log(f"[{thread_name}] Unsupported Content-Type: {content_type}")
            return self.build_error_response(415, "Unsupported Media Type - Expected application/json")
        
        # Parse JSON
        try:
            json_data = json.loads(body)
        except json.JSONDecodeError:
            log(f"[{thread_name}] Invalid JSON in request body")
            return self.build_error_response(400, "Bad Request - Invalid JSON")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        random_id = hashlib.md5(str(time.time()).encode()).hexdigest()[:4]
        filename = f"upload_{timestamp}_{random_id}.json"
        filepath = self.uploads_dir / filename
        
        # Write file
        try:
            with open(filepath, 'w') as f:
                json.dump(json_data, f, indent=2)
            
            log(f"[{thread_name}] Created file: {filepath}")
            
            # Build response
            response_data = {
                "status": "success",
                "message": "File created successfully",
                "filepath": f"/uploads/{filename}"
            }
            response_body = json.dumps(response_data, indent=2)
            
            response = f"HTTP/1.1 201 Created\r\n"
            response += "Content-Type: application/json\r\n"
            response += f"Content-Length: {len(response_body)}\r\n"
            response += f"Date: {formatdate(timeval=None, localtime=False, usegmt=True)}\r\n"
            response += "Server: Multi-threaded HTTP Server\r\n"
            response += "Connection: close\r\n"
            response += "\r\n"
            response += response_body
            
            log(f"[{thread_name}] Response: 201 Created")
            return response.encode()
            
        except Exception as e:
            log(f"[{thread_name}] Error creating file: {e}")
            return self.build_error_response(500, "Internal Server Error")
    
    def build_error_response(self, status_code, status_message):
        """Build error response"""
        error_body = f"""<!DOCTYPE html>
<html>
<head><title>{status_code} {status_message}</title></head>
<body>
<h1>{status_code} {status_message}</h1>
<hr>
<p>Multi-threaded HTTP Server</p>
</body>
</html>"""
        
        response = f"HTTP/1.1 {status_code} {status_message}\r\n"
        response += "Content-Type: text/html; charset=utf-8\r\n"
        response += f"Content-Length: {len(error_body)}\r\n"
        response += f"Date: {formatdate(timeval=None, localtime=False, usegmt=True)}\r\n"
        response += "Server: Multi-threaded HTTP Server\r\n"
        response += "Connection: close\r\n"
        response += "\r\n"
        response += error_body
        
        return response.encode()


def main():
    """Main function to start the server"""
    # Parse command-line arguments
    host = '127.0.0.1'
    port = 8080
    max_threads = 10
    
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    if len(sys.argv) > 2:
        host = sys.argv[2]
    if len(sys.argv) > 3:
        max_threads = int(sys.argv[3])
    
    # Create and start server
    server = HTTPServer(host, port, max_threads)
    server.start()


if __name__ == '__main__':
    main()