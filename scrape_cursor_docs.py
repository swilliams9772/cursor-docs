#!/usr/bin/env python3
"""
Professional web scraper for Cursor documentation.
Scrapes all pages under https://cursor.com/docs and saves in both markdown and text formats.
"""

import os
import re
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import Set, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse, urlunparse
from collections import defaultdict

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class CursorDocsScraper:
    """Professional scraper for Cursor documentation."""
    
    def __init__(
        self,
        base_url: str = "https://cursor.com/docs",
        output_dir: str = "output",
        rate_limit: float = 0.5,
        max_retries: int = 3
    ):
        """
        Initialize the scraper.
        
        Args:
            base_url: Base URL to start scraping from
            output_dir: Directory to save output files
            rate_limit: Delay between requests in seconds
            max_retries: Maximum number of retry attempts per URL
        """
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.output_dir = Path(output_dir)
        self.rate_limit = rate_limit
        self.max_retries = max_retries
        
        # Statistics tracking
        self.stats = {
            'pages_scraped': 0,
            'pages_failed': 0,
            'total_urls_found': 0,
            'start_time': None,
            'end_time': None
        }
        
        # URL tracking
        self.visited_urls: Set[str] = set()
        self.urls_to_visit: List[str] = [base_url]
        self.failed_urls: Dict[str, str] = {}
        
        # Setup
        self.setup_directories()
        self.session = self._create_session()
        self.use_playwright = False
        self.browser = None
        
    def setup_directories(self):
        """Create output directories if they don't exist."""
        (self.output_dir / "markdown").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "txt").mkdir(parents=True, exist_ok=True)
        logger.info(f"Output directories created at: {self.output_dir}")
        
    def _create_session(self) -> requests.Session:
        """Create a requests session with appropriate headers."""
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        # Don't manually set Accept-Encoding - let requests handle it
        return session
    
    def check_robots_txt(self) -> bool:
        """Check robots.txt for scraping permissions."""
        try:
            robots_url = f"https://{self.base_domain}/robots.txt"
            response = self.session.get(robots_url, timeout=10)
            if response.status_code == 200:
                logger.info("robots.txt found - checking compliance")
                # Basic check for /docs path
                if "Disallow: /docs" in response.text:
                    logger.warning("robots.txt may disallow /docs - proceed with caution")
                    return False
                else:
                    logger.info("No explicit restrictions found for /docs")
                    return True
            return True
        except Exception as e:
            logger.warning(f"Could not fetch robots.txt: {e}")
            return True
    
    def normalize_url(self, url: str) -> str:
        """Normalize URL by removing fragments and trailing slashes."""
        parsed = urlparse(url)
        # Remove fragment
        normalized = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path.rstrip('/'),
            parsed.params,
            parsed.query,
            ''  # Remove fragment
        ))
        return normalized
    
    def is_valid_docs_url(self, url: str) -> bool:
        """Check if URL is a valid documentation URL to scrape."""
        parsed = urlparse(url)
        
        # Must be same domain
        if parsed.netloc != self.base_domain:
            return False
        
        # Must be under /docs path
        if not parsed.path.startswith('/docs'):
            return False
        
        # Skip certain file types
        skip_extensions = {'.pdf', '.zip', '.jpg', '.jpeg', '.png', '.gif', '.svg'}
        if any(parsed.path.lower().endswith(ext) for ext in skip_extensions):
            return False
        
        return True
    
    def fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch page content with retry logic.
        
        Args:
            url: URL to fetch
            
        Returns:
            HTML content or None if failed
        """
        # For cursor.com/docs, use Playwright from the start (JS-rendered site)
        if 'cursor.com' in url:
            if not self.use_playwright:
                logger.info("Cursor.com detected - using Playwright for JS rendering")
                self.use_playwright = True
                self._init_playwright()
            return self._fetch_with_playwright(url)
        
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                
                # Check if page has minimal content (might be JS-rendered)
                if len(response.text.strip()) < 500:
                    logger.warning(f"Page appears to be JS-rendered: {url}")
                    if not self.use_playwright:
                        logger.info("Switching to Playwright for JS rendering")
                        self.use_playwright = True
                        self._init_playwright()
                    return self._fetch_with_playwright(url)
                
                return response.text
                
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{self.max_retries} failed for {url}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed to fetch {url} after {self.max_retries} attempts")
                    return None
        
        return None
    
    def _init_playwright(self):
        """Initialize Playwright browser."""
        try:
            from playwright.sync_api import sync_playwright
            self.playwright_context = sync_playwright().start()
            self.browser = self.playwright_context.chromium.launch(headless=True)
            logger.info("Playwright browser initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Playwright: {e}")
            self.use_playwright = False
    
    def _fetch_with_playwright(self, url: str) -> Optional[str]:
        """Fetch page using Playwright for JS-rendered content."""
        if not self.browser:
            return None
        
        try:
            page = self.browser.new_page()
            page.goto(url, wait_until="networkidle", timeout=30000)
            content = page.content()
            page.close()
            return content
        except Exception as e:
            logger.error(f"Playwright fetch failed for {url}: {e}")
            return None
    
    def extract_links(self, html: str, current_url: str) -> List[str]:
        """
        Extract all valid documentation links from HTML.
        
        Args:
            html: HTML content
            current_url: Current page URL for resolving relative links
            
        Returns:
            List of absolute URLs
        """
        soup = BeautifulSoup(html, 'lxml')
        links = []
        
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            absolute_url = urljoin(current_url, href)
            normalized_url = self.normalize_url(absolute_url)
            
            if self.is_valid_docs_url(normalized_url):
                links.append(normalized_url)
        
        return list(set(links))  # Remove duplicates
    
    def extract_main_content(self, html: str, url: str) -> Tuple[str, str]:
        """
        Extract main content and convert to markdown and text.
        
        Args:
            html: HTML content
            url: Page URL (for reference)
            
        Returns:
            Tuple of (markdown_content, text_content)
        """
        soup = BeautifulSoup(html, 'lxml')
        
        # Try to find main content area (common selectors for documentation sites)
        main_content = None
        selectors = [
            'main',
            'article',
            '[role="main"]',
            '.content',
            '.documentation',
            '.docs-content',
            '#content',
            '.main-content',
            '.markdown-body'
        ]
        
        for selector in selectors:
            main_content = soup.select_one(selector)
            if main_content:
                logger.debug(f"Found main content using selector: {selector}")
                break
        
        # If no main content found, try to remove common navigation/footer elements
        if not main_content:
            # Remove navigation, header, footer, sidebar elements
            for tag in soup.find_all(['nav', 'header', 'footer', 'aside']):
                tag.decompose()
            
            # Use body or html as fallback
            main_content = soup.find('body') or soup
        
        # Remove script and style tags
        for tag in main_content.find_all(['script', 'style', 'noscript']):
            tag.decompose()
        
        # Convert to markdown
        markdown_content = md(
            str(main_content),
            heading_style="ATX",
            bullets="-",
            code_language="",
            strip=['script', 'style']
        )
        
        # Clean up markdown
        markdown_content = self._clean_markdown(markdown_content)
        
        # Convert to plain text
        text_content = self._markdown_to_text(markdown_content)
        
        return markdown_content, text_content
    
    def _clean_markdown(self, markdown: str) -> str:
        """Clean up markdown formatting."""
        # Remove excessive newlines (more than 2)
        markdown = re.sub(r'\n{3,}', '\n\n', markdown)
        
        # Remove leading/trailing whitespace
        markdown = markdown.strip()
        
        return markdown
    
    def _markdown_to_text(self, markdown: str) -> str:
        """Convert markdown to clean plain text."""
        # Remove markdown links but keep text
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', markdown)
        
        # Remove markdown image syntax
        text = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', r'\1', text)
        
        # Remove markdown formatting
        text = re.sub(r'\*\*([^\*]+)\*\*', r'\1', text)  # Bold
        text = re.sub(r'\*([^\*]+)\*', r'\1', text)  # Italic
        text = re.sub(r'`([^`]+)`', r'\1', text)  # Inline code
        text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)  # Headers
        
        # Clean up excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = text.strip()
        
        return text
    
    def get_file_path(self, url: str, extension: str) -> Path:
        """
        Generate file path that mirrors URL structure.
        
        Args:
            url: URL to convert to file path
            extension: File extension (.md or .txt)
            
        Returns:
            Path object for the file
        """
        parsed = urlparse(url)
        path = parsed.path
        
        # Remove leading slash
        if path.startswith('/'):
            path = path[1:]
        
        # If path ends with /, append index
        if not path or path.endswith('/'):
            path += 'index'
        
        # Create subdirectory based on extension
        if extension == '.md':
            base_dir = self.output_dir / "markdown"
        else:
            base_dir = self.output_dir / "txt"
        
        # Create full path
        full_path = base_dir / f"{path}{extension}"
        
        return full_path
    
    def save_content(self, url: str, markdown_content: str, text_content: str):
        """
        Save content in both markdown and text formats.
        
        Args:
            url: Source URL
            markdown_content: Markdown formatted content
            text_content: Plain text content
        """
        # Save markdown
        md_path = self.get_file_path(url, '.md')
        md_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Add metadata header
        md_header = f"# {url}\n\nScraped from: {url}\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n---\n\n"
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(md_header + markdown_content)
        
        logger.debug(f"Saved markdown: {md_path}")
        
        # Save text
        txt_path = self.get_file_path(url, '.txt')
        txt_path.parent.mkdir(parents=True, exist_ok=True)
        
        txt_header = f"{url}\n\nScraped from: {url}\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n" + "="*80 + "\n\n"
        
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(txt_header + text_content)
        
        logger.debug(f"Saved text: {txt_path}")
    
    def scrape_page(self, url: str) -> bool:
        """
        Scrape a single page.
        
        Args:
            url: URL to scrape
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Scraping: {url}")
        
        # Fetch page
        html = self.fetch_page(url)
        if not html:
            self.stats['pages_failed'] += 1
            self.failed_urls[url] = "Failed to fetch"
            return False
        
        try:
            # Extract content
            markdown_content, text_content = self.extract_main_content(html, url)
            
            # Check if content is meaningful
            if len(markdown_content.strip()) < 50:
                logger.warning(f"Content too short for {url}, might be empty or error page")
                self.stats['pages_failed'] += 1
                self.failed_urls[url] = "Content too short"
                return False
            
            # Save content
            self.save_content(url, markdown_content, text_content)
            
            # Extract links for further crawling
            links = self.extract_links(html, url)
            for link in links:
                if link not in self.visited_urls and link not in self.urls_to_visit:
                    self.urls_to_visit.append(link)
            
            self.stats['pages_scraped'] += 1
            return True
            
        except Exception as e:
            logger.error(f"Error processing {url}: {e}", exc_info=True)
            self.stats['pages_failed'] += 1
            self.failed_urls[url] = str(e)
            return False
    
    def run(self):
        """Run the scraper."""
        logger.info("="*80)
        logger.info("Starting Cursor Documentation Scraper")
        logger.info("="*80)
        
        # Check robots.txt
        self.check_robots_txt()
        
        self.stats['start_time'] = datetime.now()
        
        try:
            while self.urls_to_visit:
                url = self.urls_to_visit.pop(0)
                
                # Skip if already visited
                if url in self.visited_urls:
                    continue
                
                self.visited_urls.add(url)
                
                # Scrape page
                self.scrape_page(url)
                
                # Update stats
                self.stats['total_urls_found'] = len(self.visited_urls) + len(self.urls_to_visit)
                
                # Rate limiting
                time.sleep(self.rate_limit)
                
                # Progress update every 10 pages
                if self.stats['pages_scraped'] % 10 == 0:
                    logger.info(f"Progress: {self.stats['pages_scraped']} pages scraped, "
                              f"{len(self.urls_to_visit)} URLs remaining")
        
        except KeyboardInterrupt:
            logger.warning("Scraping interrupted by user")
        
        finally:
            self.stats['end_time'] = datetime.now()
            self.cleanup()
            self.print_summary()
    
    def cleanup(self):
        """Cleanup resources."""
        if self.browser:
            self.browser.close()
            self.playwright_context.stop()
            logger.info("Browser closed")
    
    def print_summary(self):
        """Print scraping summary statistics."""
        duration = (self.stats['end_time'] - self.stats['start_time']).total_seconds()
        
        logger.info("="*80)
        logger.info("SCRAPING SUMMARY")
        logger.info("="*80)
        logger.info(f"Total pages scraped: {self.stats['pages_scraped']}")
        logger.info(f"Total pages failed: {self.stats['pages_failed']}")
        logger.info(f"Total URLs discovered: {self.stats['total_urls_found']}")
        logger.info(f"Duration: {duration:.2f} seconds")
        logger.info(f"Average time per page: {duration / max(self.stats['pages_scraped'], 1):.2f} seconds")
        logger.info(f"Output directory: {self.output_dir.absolute()}")
        
        if self.failed_urls:
            logger.warning(f"\nFailed URLs ({len(self.failed_urls)}):")
            for url, reason in list(self.failed_urls.items())[:10]:  # Show first 10
                logger.warning(f"  - {url}: {reason}")
            if len(self.failed_urls) > 10:
                logger.warning(f"  ... and {len(self.failed_urls) - 10} more")
        
        logger.info("="*80)


def main():
    """Main entry point."""
    scraper = CursorDocsScraper(
        base_url="https://cursor.com/docs",
        output_dir="output",
        rate_limit=0.5,  # 500ms between requests
        max_retries=3
    )
    
    scraper.run()


if __name__ == "__main__":
    main()

