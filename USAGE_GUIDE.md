# Cursor Documentation - Usage Guide

## Quick Start

The Cursor documentation has been successfully scraped and is available in two formats:

### Viewing Markdown Files

Navigate to `output/markdown/docs/` to find all documentation in Markdown format:

```bash
cd output/markdown/docs
ls -la
```

### Viewing Text Files

Navigate to `output/txt/docs/` for plain text versions:

```bash
cd output/txt/docs
ls -la
```

## Popular Documentation Pages

Here are some commonly accessed pages:

### Getting Started
- **Quickstart**: `output/markdown/docs/get-started/quickstart.md`
- **Concepts**: `output/markdown/docs/get-started/concepts.md`

### Core Features
- **Agent Overview**: `output/markdown/docs/agent/overview.md`
- **Inline Edit**: `output/markdown/docs/inline-edit/overview.md`
- **Tab Autocomplete**: `output/markdown/docs/tab/overview.md`

### Configuration
- **Keyboard Shortcuts**: `output/markdown/docs/configuration/kbd.md`
- **Themes**: `output/markdown/docs/configuration/themes.md`
- **Extensions**: `output/markdown/docs/configuration/extensions.md`

### Integrations
- **GitHub**: `output/markdown/docs/integrations/github.md`
- **Git**: `output/markdown/docs/integrations/git.md`
- **Linear**: `output/markdown/docs/integrations/linear.md`
- **Slack**: `output/markdown/docs/integrations/slack.md`

### CLI
- **CLI Overview**: `output/markdown/docs/cli/overview.md`
- **Installation**: `output/markdown/docs/cli/installation.md`
- **Using CLI**: `output/markdown/docs/cli/using.md`

### Enterprise
- **Enterprise Overview**: `output/markdown/docs/enterprise.md`
- **Security**: `output/markdown/docs/agent/security.md`
- **SSO Setup**: `output/markdown/docs/account/teams/sso.md`

## Searching the Documentation

### Using grep (for text search)

Search across all markdown files:
```bash
grep -r "search term" output/markdown/docs/
```

Search across all text files:
```bash
grep -r "search term" output/txt/docs/
```

### Using find (for file search)

Find files by name:
```bash
find output/markdown/docs -name "*agent*"
```

## Opening Files

### macOS
```bash
open output/markdown/docs/get-started/quickstart.md
```

### Linux
```bash
xdg-open output/markdown/docs/get-started/quickstart.md
```

### Any System
```bash
cat output/txt/docs/get-started/quickstart.txt
```

## Re-running the Scraper

To scrape the documentation again (to get updates):

```bash
# Activate virtual environment
source venv/bin/activate

# Run the scraper
python scrape_cursor_docs.py
```

The scraper will automatically:
- Check for new pages
- Update existing content
- Preserve the directory structure
- Show progress and statistics

## Directory Structure

```
cursor-docs/
├── output/
│   ├── markdown/          # Markdown formatted files
│   │   └── docs/
│   │       ├── account/
│   │       ├── agent/
│   │       ├── cli/
│   │       ├── configuration/
│   │       ├── context/
│   │       └── ... (more categories)
│   └── txt/              # Plain text files
│       └── docs/         # (mirrors markdown structure)
├── venv/                 # Python virtual environment
├── scrape_cursor_docs.py # Main scraper script
├── requirements.txt      # Python dependencies
├── README.md            # Detailed documentation
├── SCRAPING_REPORT.md   # Last scraping report
└── USAGE_GUIDE.md       # This file

```

## Tips

1. **Markdown files** are better for:
   - Reading with proper formatting
   - Importing into note-taking apps
   - Viewing in Markdown editors
   - Following links and code blocks

2. **Text files** are better for:
   - Quick terminal viewing
   - Text processing and analysis
   - Simple searches
   - Lower file overhead

3. **Both formats** include:
   - Source URL in header
   - Scrape date timestamp
   - Full content of the page

## Need Help?

- Check `README.md` for detailed scraper documentation
- Review `SCRAPING_REPORT.md` for the latest scraping statistics
- See `requirements.txt` for dependencies

---

Happy reading! 📚

