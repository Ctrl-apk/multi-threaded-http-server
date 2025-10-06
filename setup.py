#!/usr/bin/env python3
"""
Setup script to create project structure and test files
"""

import os
from pathlib import Path

def create_html_file(filename, title, content):
    """Create an HTML file"""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            line-height: 1.6;
        }}
        h1 {{ color: #333; }}
        nav {{
            background: #f4f4f4;
            padding: 10px;
            margin-bottom: 20px;
        }}
        nav a {{
            margin-right: 15px;
            text-decoration: none;
            color: #0066cc;
        }}
        .content {{
            background: #fff;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 5px;
        }}
    </style>
</head>
<body>
    <nav>
        <a href="/">Home</a>
        <a href="/about.html">About</a>
        <a href="/contact.html">Contact</a>
    </nav>
    <div class="content">
        <h1>{title}</h1>
        {content}
    </div>
</body>
</html>"""
    
    with open(filename, 'w') as f:
        f.write(html)
    print(f"Created: {filename}")

def create_text_file(filename, content):
    """Create a text file"""
    with open(filename, 'w') as f:
        f.write(content)
    print(f"Created: {filename}")

def create_image_placeholder(filename, size_kb=100):
    """Create a placeholder binary file"""
    # Create a simple binary file
    data = bytes([i % 256 for i in range(size_kb * 1024)])
    with open(filename, 'wb') as f:
        f.write(data)
    print(f"Created: {filename} ({size_kb}KB)")

def main():
    """Setup project structure"""
    print("Setting up Multi-threaded HTTP Server project...\n")
    
    # Create directories
    resources_dir = Path('resources')
    uploads_dir = resources_dir / 'uploads'
    
    resources_dir.mkdir(exist_ok=True)
    uploads_dir.mkdir(exist_ok=True)
    print(f"Created directory: {resources_dir}")
    print(f"Created directory: {uploads_dir}\n")
    
    # Create HTML files
    create_html_file(
        resources_dir / 'index.html',
        'Home - Multi-threaded HTTP Server',
        """
        <p>Welcome to the Multi-threaded HTTP Server!</p>
        <h2>Features</h2>
        <ul>
            <li>Multi-threaded request handling</li>
            <li>Binary file transfer support</li>
            <li>Keep-alive connections</li>
            <li>Security features</li>
            <li>JSON POST handling</li>
        </ul>
        <h2>Test Files</h2>
        <ul>
            <li><a href="/sample.txt" download>sample.txt</a></li>
            <li><a href="/document.txt" download>document.txt</a></li>
            <li><a href="/logo.png" download>logo.png</a></li>
            <li><a href="/photo.jpg" download>photo.jpg</a></li>
            <li><a href="/large_image.png" download>large_image.png</a></li>
        </ul>
        """
    )
    
    create_html_file(
        resources_dir / 'about.html',
        'About',
        """
        <p>Custom HTTP server built from scratch using socket programming.</p>
        <h2>Technical Details</h2>
        <ul>
            <li>Language: Python 3</li>
            <li>Architecture: Multi-threaded with thread pool</li>
            <li>Protocol: HTTP/1.1 and HTTP/1.0</li>
        </ul>
        """
    )
    
    create_html_file(
        resources_dir / 'contact.html',
        'Contact',
        """
        <p>Educational project for network programming.</p>
        <h2>Course Information</h2>
        <p>Network Programming Assignment<br>October 2025</p>
        """
    )
    
    # Create text files
    create_text_file(
        resources_dir / 'sample.txt',
        """Sample text file for testing binary download.
        
Special characters: !@#$%^&*()
Numbers: 0123456789
End of file."""
    )
    
    create_text_file(
        resources_dir / 'document.txt',
        """HTTP Server Documentation
        
This server implements:
- Socket programming
- Multi-threading
- Binary file transfer
- JSON handling
- Security measures"""
    )
    
    # Create image placeholders
    create_image_placeholder(resources_dir / 'logo.png', 50)
    create_image_placeholder(resources_dir / 'photo.jpg', 200)
    create_image_placeholder(resources_dir / 'large_image.png', 1200)
    create_image_placeholder(resources_dir / 'image2.jpg', 300)
    create_image_placeholder(resources_dir / 'photo.jpeg', 250)

    print("\n✅ Setup complete! Run 'python3 server.py' to start the server.")

if __name__ == '__main__':
    main()