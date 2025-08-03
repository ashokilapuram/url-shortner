# URL Shortener Service

A simple URL shortening service built with Flask, similar to bit.ly or tinyurl.

## Prerequisites

- Python 3.8+ installed

## Setup (Should take < 5 minutes)

1. **Clone/download this repository**
2. **Navigate to the assignment directory**
   ```bash
   cd url-shortner
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the application**
   ```bash
   python -m flask --app app.main run
   ```

5. **The API will be available at http://localhost:5000**
6. **Run tests with: pytest**

## Core Requirements

### Shorten URL Endpoint
- **POST** `/api/shorten`
- Accept a long URL in the request body
- Return a short code (e.g., "abc123")
- Store the mapping for later retrieval

### Redirect Endpoint
- **GET** `/<short_code>`
- Redirect to the original URL
- Return 404 if short code doesn't exist
- Track each redirect (increment click count)

### Analytics Endpoint
- **GET** `/api/stats/<short_code>`
- Return click count for the short code
- Return creation timestamp
- Return the original URL

## Technical Requirements

- URLs must be validated before shortening
- Short codes should be 6 characters (alphanumeric)
- Handle concurrent requests properly
- Include basic error handling
- Write at least 5 tests covering core functionality

## Example API Usage

### Shorten a URL
```bash
curl -X POST http://localhost:5000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com/very/long/url"}'
```

**Response:** `{"short_code": "abc123", "short_url": "http://localhost:5000/abc123"}`

### Use the short URL (this redirects)
```bash
curl -L http://localhost:5000/abc123
```

### Get analytics
```bash
curl http://localhost:5000/api/stats/abc123
```

**Response:** `{"url": "https://www.example.com/very/long/url", "clicks": 5, "created_at": "2024-01-01T10:00:00"}`

## Testing

Run the test suite:
```bash
pytest
```

The test suite includes 11 comprehensive tests covering:
- Health check endpoint
- URL shortening (success and error cases)
- URL validation
- Redirect functionality
- Analytics endpoint
- Error handling
- Concurrent request handling
- Click counting
- Short code uniqueness

## Implementation Details

### Architecture
- **Flask Blueprint**: Modular application structure
- **In-Memory Storage**: Simple dictionaries for URL mappings, click counts, and timestamps
- **Thread Safety**: Threading locks for concurrent access
- **URL Validation**: Proper URL parsing and validation using `urllib.parse`
- **Error Handling**: Comprehensive error responses with appropriate HTTP status codes

### Key Features
- **6-character short codes**: Alphanumeric codes (A-Z, a-z, 0-9)
- **Unique code generation**: Ensures no duplicate short codes
- **Click tracking**: Increments counter on each redirect
- **Timestamp tracking**: Records creation time for each short URL
- **Proper HTTP status codes**: 201 for creation, 302 for redirects, 404 for not found

### Data Structures
- `url_mappings`: Maps short codes to original URLs
- `click_counts`: Tracks click count for each short code
- `creation_timestamps`: Stores creation timestamp for each short code

## Error Handling

The service handles various error cases:
- Missing URL in request (400)
- Invalid URL format (400)
- Non-existent short codes (404)
- Internal server errors (500)

All errors return appropriate HTTP status codes and JSON error messages.

## Files Structure

```
url-shortner/
├── app/
│   ├── __init__.py          # Flask app factory
│   └── main.py              # Main application logic with all endpoints
├── tests/
│   ├── __init__.py          # Tests package
│   └── test_url_shortener.py # Comprehensive test suite
├── app.py                   # Application entry point
├── requirements.txt         # Dependencies
├── README.md               # This file
└── CHANGES.md              # Implementation notes
``` 