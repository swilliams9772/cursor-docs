# Cursor Documentation Scraper

A professional web scraper designed to extract and save all documentation pages from [https://cursor.com/docs](https://cursor.com/docs) in both Markdown and plain text formats.

## Features

- **Intelligent Hybrid Scraping**: Automatically detects if JavaScript rendering is needed and switches between requests and Playwright
- **Recursive URL Discovery**: Finds and follows all documentation links automatically
- **Smart Content Extraction**: Identifies main content areas while filtering out navigation, headers, and footers
- **Dual Format Output**: Saves content in both Markdown (.md) and plain text (.txt) formats
- **URL Structure Mirroring**: Organizes files to match the website's URL structure
- **Professional Features**:
  - Rate limiting (500ms delay between requests)
  - Retry logic with exponential backoff
  - Comprehensive logging with timestamps
  - Progress tracking and statistics
  - Robots.txt compliance checking
  - Duplicate URL detection

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone or download this project

2. Install required dependencies:

```bash
pip install -r requirements.txt
```

3. Install Playwright browsers (required for JavaScript-rendered pages):

```bash
playwright install chromium
```

## Usage

### Basic Usage

Simply run the scraper:

```bash
python scrape_cursor_docs.py
```

The scraper will:
1. Start at `https://cursor.com/docs`
2. Discover all linked documentation pages
3. Extract and save content in both formats
4. Display progress and statistics

### Output Structure

Content is saved in the `output/` directory:

```
output/
├── markdown/
│   └── docs/
│       ├── index.md
│       ├── getting-started.md
│       ├── features/
│       │   ├── chat.md
│       │   └── ...
│       └── ...
└── txt/
    └── docs/
        ├── index.txt
        ├── getting-started.txt
        ├── features/
        │   ├── chat.txt
        │   └── ...
        └── ...
```

### Markdown Format

Each `.md` file includes:
- Metadata header (source URL and scrape date)
- Preserved heading hierarchy
- Code blocks with syntax highlighting
- Formatted lists and emphasis
- Functional internal and external links

### Text Format

Each `.txt` file includes:
- Metadata header
- Clean plain text content
- Preserved structure and line breaks
- Stripped HTML/Markdown syntax

## Configuration

You can customize the scraper by modifying the parameters in the `main()` function:

```python
scraper = CursorDocsScraper(
    base_url="https://cursor.com/docs",  # Starting URL
    output_dir="output",                  # Output directory
    rate_limit=0.5,                       # Delay between requests (seconds)
    max_retries=3                         # Retry attempts per URL
)
```

## Advanced Features

### Rate Limiting

Default: 500ms between requests to be respectful to the server. Adjust `rate_limit` parameter if needed.

### Error Handling

- Automatic retry with exponential backoff
- Failed URLs are logged with reasons
- Scraping continues even if individual pages fail

### Logging

Comprehensive logging provides:
- Real-time progress updates
- Error messages with context
- Final summary statistics
- Failed URL reports

### Robots.txt Compliance

The scraper checks `robots.txt` before starting and logs any potential restrictions.

## Output Examples

### Markdown Output

```markdown
# https://cursor.com/docs/getting-started

Scraped from: https://cursor.com/docs/getting-started
Date: 2025-11-04 10:30:00

---

# Getting Started

Welcome to Cursor documentation...

## Installation

Follow these steps...
```

### Text Output

```
https://cursor.com/docs/getting-started

Scraped from: https://cursor.com/docs/getting-started
Date: 2025-11-04 10:30:00

================================================================================

Getting Started

Welcome to Cursor documentation...

Installation

Follow these steps...
```

## Troubleshooting

### Issue: "Failed to fetch" errors

**Solution**: Check your internet connection and ensure the website is accessible.

### Issue: Content appears empty or truncated

**Solution**: The scraper will automatically switch to Playwright for JavaScript-rendered pages. Ensure Playwright is installed:

```bash
playwright install chromium
```

### Issue: Rate limit or blocking

**Solution**: Increase the `rate_limit` parameter to add more delay between requests:

```python
scraper = CursorDocsScraper(rate_limit=1.0)  # 1 second delay
```

### Issue: Memory usage is high

**Solution**: For large documentation sites, the scraper maintains a list of URLs. This is normal behavior.

## Statistics

After scraping completes, you'll see a summary like:

```
================================================================================
SCRAPING SUMMARY
================================================================================
Total pages scraped: 45
Total pages failed: 2
Total URLs discovered: 47
Duration: 67.32 seconds
Average time per page: 1.50 seconds
Output directory: /path/to/output
================================================================================
```

## Technical Details

### Content Extraction Strategy

1. Attempts to locate main content using common selectors (main, article, etc.)
2. Falls back to removing navigation/footer elements
3. Converts HTML to Markdown using markdownify
4. Generates clean plain text from Markdown

### URL Discovery

- Extracts all links from each page
- Filters to only include `/docs` paths
- Normalizes URLs (removes fragments, trailing slashes)
- Prevents duplicate processing

### Hybrid Approach

1. **Phase 1**: Uses requests + BeautifulSoup (fast)
2. **Phase 2**: If content appears minimal, switches to Playwright (handles JavaScript)
3. All subsequent pages use the detected method

## Dependencies

- `requests`: HTTP client for fetching pages
- `beautifulsoup4`: HTML parsing
- `lxml`: Fast HTML parser
- `playwright`: JavaScript rendering for dynamic content
- `markdownify`: HTML to Markdown conversion

## License

This scraper is provided as-is for educational and documentation archival purposes. Please respect the website's terms of service and robots.txt when scraping.

## Best Practices

- Run during off-peak hours when possible
- Use appropriate rate limiting
- Check robots.txt compliance
- Store output responsibly
- Don't redistribute scraped content without permission

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the logs for specific error messages
3. Adjust configuration parameters as needed

---

**Note**: This scraper is designed specifically for Cursor documentation but can be adapted for other documentation sites with minimal modifications to the content extraction selectors.

