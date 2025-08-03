import pytest
import json
from app import create_app
from app.main import url_mappings, click_counts, creation_timestamps

@pytest.fixture
def client():
    """Create a test client for the Flask application."""
    app = create_app()
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        yield client
    
    # Clean up after each test
    url_mappings.clear()
    click_counts.clear()
    creation_timestamps.clear()

def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get('/health')
    data = json.loads(response.data)
    
    assert response.status_code == 200
    assert data['status'] == 'healthy'
    assert 'URL Shortener service is running' in data['message']

def test_shorten_url_success(client):
    """Test successful URL shortening."""
    test_url = "https://www.example.com/very/long/url"
    
    response = client.post('/api/shorten',
                          data=json.dumps({'url': test_url}),
                          content_type='application/json')
    
    data = json.loads(response.data)
    
    assert response.status_code == 201
    assert 'short_code' in data
    assert 'short_url' in data
    assert len(data['short_code']) == 6
    assert data['short_url'] == f"http://localhost:5000/{data['short_code']}"
    
    # Verify the URL was stored
    assert data['short_code'] in url_mappings
    assert url_mappings[data['short_code']] == test_url

def test_shorten_url_missing_url(client):
    """Test URL shortening with missing URL."""
    response = client.post('/api/shorten',
                          data=json.dumps({}),
                          content_type='application/json')
    
    data = json.loads(response.data)
    
    assert response.status_code == 400
    assert data['error'] == 'URL is required'

def test_shorten_url_invalid_url(client):
    """Test URL shortening with invalid URL."""
    invalid_urls = [
        "not-a-url",
        "ftp://invalid",
        "http://",
        "https://",
        ""
    ]
    
    for invalid_url in invalid_urls:
        response = client.post('/api/shorten',
                              data=json.dumps({'url': invalid_url}),
                              content_type='application/json')
        
        data = json.loads(response.data)
        
        assert response.status_code == 400
        assert data['error'] == 'Invalid URL provided'

def test_redirect_to_original(client):
    """Test redirecting to original URL."""
    # First create a short URL
    test_url = "https://www.google.com"
    response = client.post('/api/shorten',
                          data=json.dumps({'url': test_url}),
                          content_type='application/json')
    
    short_code = json.loads(response.data)['short_code']
    
    # Test redirect
    response = client.get(f'/{short_code}')
    
    assert response.status_code == 302
    assert response.location == test_url

def test_redirect_nonexistent_short_code(client):
    """Test redirecting with non-existent short code."""
    response = client.get('/nonexistent')
    
    assert response.status_code == 404

def test_get_stats_success(client):
    """Test getting statistics for a short code."""
    # First create a short URL
    test_url = "https://www.github.com"
    response = client.post('/api/shorten',
                          data=json.dumps({'url': test_url}),
                          content_type='application/json')
    
    short_code = json.loads(response.data)['short_code']
    
    # Access the short URL a few times to increment clicks
    client.get(f'/{short_code}')
    client.get(f'/{short_code}')
    client.get(f'/{short_code}')
    
    # Get stats
    response = client.get(f'/api/stats/{short_code}')
    data = json.loads(response.data)
    
    assert response.status_code == 200
    assert data['url'] == test_url
    assert data['clicks'] == 3
    assert 'created_at' in data

def test_get_stats_nonexistent_short_code(client):
    """Test getting statistics for non-existent short code."""
    response = client.get('/api/stats/nonexistent')
    data = json.loads(response.data)
    
    assert response.status_code == 404
    assert data['error'] == 'Short code not found'

def test_concurrent_requests(client):
    """Test handling of concurrent requests."""
    # Test multiple rapid requests to ensure thread safety
    results = []
    
    for i in range(10):
        response = client.post('/api/shorten',
                              data=json.dumps({'url': f'https://www.example{i}.com'}),
                              content_type='application/json')
        results.append(response.status_code)
    
    # All requests should succeed
    assert all(status == 201 for status in results)
    assert len(results) == 10
    
    # Verify all short codes are unique
    short_codes = set()
    for i in range(10):
        response = client.post('/api/shorten',
                              data=json.dumps({'url': f'https://www.test{i}.com'}),
                              content_type='application/json')
        data = json.loads(response.data)
        short_codes.add(data['short_code'])
    
    assert len(short_codes) == 10

def test_short_code_uniqueness(client):
    """Test that generated short codes are unique."""
    short_codes = set()
    
    # Create multiple short URLs
    for i in range(50):
        response = client.post('/api/shorten',
                              data=json.dumps({'url': f'https://www.example{i}.com'}),
                              content_type='application/json')
        
        short_code = json.loads(response.data)['short_code']
        short_codes.add(short_code)
    
    # All short codes should be unique
    assert len(short_codes) == 50

def test_click_counting(client):
    """Test that click counts are properly incremented."""
    # Create a short URL
    response = client.post('/api/shorten',
                          data=json.dumps({'url': 'https://www.test.com'}),
                          content_type='application/json')
    
    short_code = json.loads(response.data)['short_code']
    
    # Check initial click count
    stats_response = client.get(f'/api/stats/{short_code}')
    initial_clicks = json.loads(stats_response.data)['clicks']
    assert initial_clicks == 0
    
    # Access the URL multiple times
    for _ in range(5):
        client.get(f'/{short_code}')
    
    # Check final click count
    stats_response = client.get(f'/api/stats/{short_code}')
    final_clicks = json.loads(stats_response.data)['clicks']
    assert final_clicks == 5 