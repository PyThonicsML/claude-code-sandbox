# claude-code-sandbox

Testing repository for Claude Code experiments and general automation projects

## Job Board Scraper

A simple Python script that scrapes job postings from job boards and saves the results to a JSON file.

### Features

- Scrapes job listings from any job board URL
- Extracts common job information (title, company, location, salary, etc.)
- Supports pagination to scrape multiple pages
- Respectful scraping with configurable delays
- Saves results in a structured JSON format
- Generic parser that works with common job board HTML structures

### Installation

1. Install Python 3.7 or higher
2. Install dependencies:

```bash
pip install -r requirements.txt
```

### Usage

Basic usage:

```bash
python job_scraper.py <URL>
```

#### Command-line Options

- `url` (required): The URL of the job board to scrape
- `-o, --output`: Output JSON filename (default: `jobs.json`)
- `-p, --pages`: Number of pages to scrape (default: 1)
- `-d, --delay`: Delay between requests in seconds (default: 1.0)

#### Examples

Scrape first page and save to default output:
```bash
python job_scraper.py https://example.com/jobs
```

Scrape 5 pages with custom output filename:
```bash
python job_scraper.py https://example.com/jobs -p 5 -o output.json
```

Scrape with 2-second delay between requests:
```bash
python job_scraper.py https://example.com/jobs -p 3 -d 2.0
```

### Output Format

The script generates a JSON file with the following structure:

```json
{
  "scraped_at": "2025-10-20T12:34:56.789",
  "total_jobs": 25,
  "jobs": [
    {
      "title": "Software Engineer",
      "company": "Tech Company",
      "location": "San Francisco, CA",
      "job_type": "Full-time",
      "salary": "$120k - $180k",
      "description": "Job description...",
      "url": "https://example.com/jobs/12345",
      "scraped_at": "2025-10-20T12:34:56.789"
    }
  ]
}
```

### Customization

The scraper uses generic selectors to work with common job board structures. If you need to scrape a specific job board, you may need to customize the parsing logic in the `_parse_job_listings()` and `_extract_job_info()` methods in `job_scraper.py`.

To customize for a specific site:

1. Inspect the HTML structure of the target job board
2. Modify the CSS selectors to match the site's structure
3. Update the extraction logic for specific fields

### Important Notes

#### Ethical Scraping

- Always check the website's `robots.txt` file and Terms of Service
- Use appropriate delays between requests (default is 1 second)
- Don't overload servers with too many requests
- Consider using the site's API if available

#### Legal Considerations

- Web scraping may be subject to legal restrictions
- Respect copyright and terms of service
- This tool is for educational and personal use
- Always get permission when scraping at scale

### Troubleshooting

If no jobs are found:
- The HTML selectors may not match the target site's structure
- Check the console output for errors
- Inspect the target site's HTML and adjust the parsing logic
- Some sites may require authentication or have anti-bot protection

### Requirements

- Python 3.7+
- requests
- beautifulsoup4
