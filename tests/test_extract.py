import pytest
from unittest.mock import Mock, patch
from utils.extract import scrape_single_page, scrape_all_pages, extract_data

def test_scrape_single_page_success():
    """Test scraping satu halaman berhasil."""
    mock_html = """
    <html><body>
    <h3>T-shirt 1</h3>
    $100.00
    Rating: ⭐ 4.5 / 5
    3 Colors
    Size: M
    Gender: Men
    
    <h3>Jacket 2</h3>
    $200.00
    Rating: ⭐ 3.8 / 5
    2 Colors
    Size: L
    Gender: Women
    </body></html>
    """
    
    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.content = mock_html
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        result = scrape_single_page('https://example.com')
        
        assert len(result) == 2
        assert result[0]['Title'] == 'T-shirt 1'
        assert result[0]['Price'] == '$100.00'
        assert result[0]['Rating'] == 'Rating: ⭐ 4.5 / 5'
        assert result[0]['Colors'] == '3 Colors'
        assert result[0]['Size'] == 'Size: M'
        assert result[0]['Gender'] == 'Gender: Men'

def test_scrape_single_page_request_error():
    """Test handling error saat request."""
    with patch('requests.get', side_effect=Exception("Network error")):
        result = scrape_single_page('https://example.com')
        assert result == []

def test_scrape_all_pages():
    """Test scraping multiple pages."""
    with patch('utils.extract.scrape_single_page') as mock_scrape:
        mock_scrape.side_effect = [
            [{'Title': 'Product 1'}],  # Page 1
            [{'Title': 'Product 2'}],  # Page 2
            []  # Page 3 empty, stop
        ]
        
        result = scrape_all_pages(max_pages=5)
        
        assert len(result) == 2
        assert 'timestamp' in result[0]
        mock_scrape.assert_called()

def test_scrape_single_page_parse_error():
    """Test handling parse error."""
    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.content = "<html><body>Invalid content</body></html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        result = scrape_single_page('https://example.com')
        assert result == []  # No products found