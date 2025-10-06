# Multi-threaded HTTP Server

## Overview
A fully functional multi-threaded HTTP server implementation using low-level socket programming in Python. This server handles concurrent connections, serves static files, processes JSON data, and implements various HTTP protocol features.

## Features

### Core Functionality
- ✅ Multi-threaded architecture with configurable thread pool
- ✅ Concurrent client handling with connection queuing
- ✅ HTTP/1.1 and HTTP/1.0 support
- ✅ Keep-alive connection support
- ✅ GET and POST method handling
- ✅ Binary file transfer (images, text files)
- ✅ JSON data processing

### Security Features
- ✅ Path traversal attack prevention
- ✅ Host header validation
- ✅ Request size limits
- ✅ Canonicalized path checking
- ✅ Security violation logging

### Connection Management
- ✅ Persistent connections (keep-alive)
- ✅ Connection timeout (30 seconds)
- ✅ Maximum requests per connection (100)
- ✅ Graceful connection handling

## Requirements

- Python 3.7 or higher
- No external dependencies (uses only standard library)

## Installation

1. Clone the repository or download all files
2. Create the directory structure:

```bash
python3 setup.py
```

## Usage

### Basic Usage
```bash
python3 server.py
```
Server starts on http://127.0.0.1:8080

### Custom Configuration
```bash
python3 server.py [port] [host] [max_threads]
```

Examples:
```bash
# Custom port
python3 server.py 9000

# Custom host and port
python3 server.py 8000 0.0.0.0

# Full configuration
python3 server.py 8000 0.0.0.0 20
```

## Directory Structure

```
project/
├── server.py              # Main server implementation
├── setup.py              # Setup script
├── test_server.py        # Testing script
├── README.md             # This file
└── resources/            # Static files directory
    ├── index.html
    ├── about.html
    ├── contact.html
    ├── document.txt
    ├── sample.txt
    ├── logo.png
    ├── large_image.png
    ├── photo1.jpeg
    ├── photo2.jpeg
    └── uploads/          # POST upload directory
```

## Testing

Run the test suite:
```bash
python3 test_server.py
```

### Manual Testing with curl

Test GET request:
```bash
curl http://localhost:8080/index.html
```

Test binary download:
```bash
curl -O http://localhost:8080/logo.png
```

Test POST request:
```bash
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{"test": "data", "value": 123}'
```

## Implementation Details

### Thread Pool Architecture
- Fixed-size thread pool (default: 10 threads)
- Connection queue for overflow handling
- Thread-safe operations using locks
- Worker threads process connections from queue

### Binary Transfer Implementation
- Files read in binary mode
- Efficient chunked transfer
- Content-Disposition header for downloads
- Data integrity maintained

### Security Measures
1. **Path Traversal Protection**
   - Path canonicalization
   - Whitelist-based directory access
   - Blocks .., //, and absolute paths

2. **Host Validation**
   - Mandatory Host header
   - Whitelist of valid hosts
   - Prevents host header attacks

## Author

Student Implementation for Network Programming Course
October 2025
