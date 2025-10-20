#!/usr/bin/env python3
"""
Job Board Scraper
A simple script to scrape job postings from a job board and save to JSON.
"""

import requests
from bs4 import BeautifulSoup
import json
import argparse
from datetime import datetime
from typing import List, Dict
import time


class JobScraper:
    """Scrapes job postings from a job board."""

    def __init__(self, base_url: str, delay: float = 1.0):
        """
        Initialize the scraper.

        Args:
            base_url: The base URL of the job board
            delay: Delay between requests in seconds (be respectful!)
        """
        self.base_url = base_url
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape_jobs(self, max_pages: int = 1) -> List[Dict]:
        """
        Scrape job postings from the job board.

        Args:
            max_pages: Maximum number of pages to scrape

        Returns:
            List of job dictionaries
        """
        jobs = []

        for page in range(1, max_pages + 1):
            print(f"Scraping page {page}...")

            try:
                # Construct URL for pagination
                url = f"{self.base_url}?page={page}" if page > 1 else self.base_url

                response = self.session.get(url, timeout=10)
                response.raise_for_status()

                soup = BeautifulSoup(response.content, 'html.parser')
                page_jobs = self._parse_job_listings(soup)

                if not page_jobs:
                    print("No more jobs found, stopping.")
                    break

                jobs.extend(page_jobs)
                print(f"Found {len(page_jobs)} jobs on page {page}")

                # Be respectful - add delay between requests
                if page < max_pages:
                    time.sleep(self.delay)

            except requests.RequestException as e:
                print(f"Error fetching page {page}: {e}")
                break

        return jobs

    def _parse_job_listings(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Parse job listings from the page.

        This is a generic parser - you may need to customize the selectors
        based on the specific job board you're scraping.

        Args:
            soup: BeautifulSoup object of the page

        Returns:
            List of job dictionaries
        """
        jobs = []

        # Try common job listing selectors
        # These are examples - adjust based on your target site
        job_cards = soup.find_all(['article', 'div'], class_=lambda x: x and any(
            keyword in x.lower() for keyword in ['job', 'posting', 'listing', 'card']
        ))

        # If no jobs found with class-based search, try other methods
        if not job_cards:
            job_cards = soup.find_all('article')

        if not job_cards:
            # Try finding list items that might be jobs
            job_cards = soup.find_all('li', class_=lambda x: x and 'job' in x.lower())

        for card in job_cards:
            job = self._extract_job_info(card)
            if job and job.get('title'):  # Only add if we got at least a title
                jobs.append(job)

        return jobs

    def _extract_job_info(self, card) -> Dict:
        """
        Extract job information from a job card.

        Args:
            card: BeautifulSoup element containing job info

        Returns:
            Dictionary with job information
        """
        job = {}

        # Try to find title
        title_elem = (
            card.find(['h1', 'h2', 'h3', 'h4'], class_=lambda x: x and 'title' in x.lower()) or
            card.find(['h1', 'h2', 'h3', 'h4']) or
            card.find('a', class_=lambda x: x and 'title' in x.lower())
        )
        if title_elem:
            job['title'] = title_elem.get_text(strip=True)

        # Try to find company
        company_elem = card.find(class_=lambda x: x and 'company' in x.lower())
        if company_elem:
            job['company'] = company_elem.get_text(strip=True)

        # Try to find location
        location_elem = card.find(class_=lambda x: x and 'location' in x.lower())
        if location_elem:
            job['location'] = location_elem.get_text(strip=True)

        # Try to find job type (full-time, part-time, etc.)
        type_elem = card.find(class_=lambda x: x and any(
            keyword in x.lower() for keyword in ['type', 'employment']
        ))
        if type_elem:
            job['job_type'] = type_elem.get_text(strip=True)

        # Try to find salary
        salary_elem = card.find(class_=lambda x: x and 'salary' in x.lower())
        if salary_elem:
            job['salary'] = salary_elem.get_text(strip=True)

        # Try to find description
        desc_elem = card.find(class_=lambda x: x and 'description' in x.lower())
        if desc_elem:
            job['description'] = desc_elem.get_text(strip=True)[:500]  # Limit length

        # Try to find job link
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            # Make absolute URL if relative
            if href.startswith('/'):
                from urllib.parse import urljoin
                job['url'] = urljoin(self.base_url, href)
            elif href.startswith('http'):
                job['url'] = href

        # Add scrape timestamp
        job['scraped_at'] = datetime.now().isoformat()

        return job


def save_to_json(jobs: List[Dict], filename: str):
    """
    Save jobs to a JSON file.

    Args:
        jobs: List of job dictionaries
        filename: Output filename
    """
    data = {
        'scraped_at': datetime.now().isoformat(),
        'total_jobs': len(jobs),
        'jobs': jobs
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Saved {len(jobs)} jobs to {filename}")


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description='Scrape job postings from a job board'
    )
    parser.add_argument(
        'url',
        help='URL of the job board to scrape'
    )
    parser.add_argument(
        '-o', '--output',
        default='jobs.json',
        help='Output JSON file (default: jobs.json)'
    )
    parser.add_argument(
        '-p', '--pages',
        type=int,
        default=1,
        help='Number of pages to scrape (default: 1)'
    )
    parser.add_argument(
        '-d', '--delay',
        type=float,
        default=1.0,
        help='Delay between requests in seconds (default: 1.0)'
    )

    args = parser.parse_args()

    print(f"Starting job scraper...")
    print(f"Target: {args.url}")
    print(f"Pages: {args.pages}")
    print(f"Output: {args.output}\n")

    # Create scraper and scrape jobs
    scraper = JobScraper(args.url, delay=args.delay)
    jobs = scraper.scrape_jobs(max_pages=args.pages)

    if jobs:
        save_to_json(jobs, args.output)
        print(f"\nSummary:")
        print(f"  Total jobs scraped: {len(jobs)}")
        if jobs:
            print(f"\nSample job:")
            print(f"  Title: {jobs[0].get('title', 'N/A')}")
            print(f"  Company: {jobs[0].get('company', 'N/A')}")
            print(f"  Location: {jobs[0].get('location', 'N/A')}")
    else:
        print("\n⚠ No jobs found. The selectors may need to be adjusted for this job board.")
        print("  Check the HTML structure of the target site and modify the parsing logic.")


if __name__ == '__main__':
    main()
