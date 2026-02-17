"""
Database scraper with Linkup and Fullenrich integration.
Combines web scraping, data enrichment, and contact verification.
"""

import os
import logging
import json
from typing import Optional, List, Dict, Any
from datetime import datetime
from pathlib import Path
import requests
from bs4 import BeautifulSoup

from clients.fullenrich import FullenrichClient, CompanyProfile, IndividualProfile
from mcp_servers.linkup import LinkupMCPServer

logger = logging.getLogger(__name__)


class DatabaseScraper:
    """Main database scraper with enrichment and verification."""

    def __init__(
        self,
        fullenrich_key: Optional[str] = None,
        linkup_key: Optional[str] = None,
        output_dir: Optional[str] = None,
    ):
        """
        Initialize database scraper.

        Args:
            fullenrich_key: Fullenrich API key
            linkup_key: Linkup API key
            output_dir: Directory for output files
        """
        self.fullenrich = FullenrichClient(api_key=fullenrich_key)
        self.linkup = LinkupMCPServer(api_key=linkup_key)
        self.output_dir = Path(output_dir or os.getenv("SCRAPING_OUTPUT_DIR", "./data/scrapes"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = int(os.getenv("REQUEST_TIMEOUT", 30))
        self.max_retries = int(os.getenv("MAX_RETRIES", 3))

    def scrape_url(
        self,
        url: str,
        selector: Optional[str] = None,
        verify_ssl: bool = True,
    ) -> List[Dict[str, str]]:
        """
        Scrape data from a URL.

        Args:
            url: URL to scrape
            selector: Optional CSS selector to extract specific elements
            verify_ssl: Whether to verify SSL certificates

        Returns:
            List of extracted data dictionaries
        """
        logger.info(f"Scraping URL: {url}")
        try:
            response = requests.get(
                url,
                timeout=self.timeout,
                verify=verify_ssl,
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            if selector:
                elements = soup.select(selector)
                return [
                    {
                        "text": elem.get_text(strip=True),
                        "html": str(elem),
                        "attrs": dict(elem.attrs),
                    }
                    for elem in elements
                ]
            else:
                return [{"html": str(soup)}]

        except requests.exceptions.RequestException as e:
            logger.error(f"Error scraping URL {url}: {e}")
            raise

    def enrich_scraped_companies(
        self,
        companies: List[Dict[str, str]],
    ) -> List[Dict[str, Any]]:
        """
        Enrich scraped company data with Fullenrich.

        Args:
            companies: List of company dictionaries with 'name' field

        Returns:
            List of enriched company dictionaries
        """
        logger.info(f"Enriching {len(companies)} companies with Fullenrich")

        enriched = []
        for company in companies:
            try:
                profile = self.fullenrich.enrich_company(
                    name=company.get("name"),
                    website=company.get("website"),
                    domain=company.get("domain"),
                )
                enriched_data = {
                    "original": company,
                    "enriched": profile.model_dump(),
                }
                enriched.append(enriched_data)
            except Exception as e:
                logger.error(f"Error enriching company {company.get('name')}: {e}")
                continue

        return enriched

    def verify_and_enrich_contacts(
        self,
        contacts: List[Dict[str, str]],
        verify_via_linkup: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Verify contacts via Linkup and enrich with Fullenrich.

        Args:
            contacts: List of contact dictionaries
            verify_via_linkup: Whether to verify contacts via Linkup

        Returns:
            List of verified and enriched contact dictionaries
        """
        logger.info(f"Processing {len(contacts)} contacts")

        processed = []

        # Verify via Linkup
        if verify_via_linkup and contacts:
            try:
                validation_results = self.linkup.verify_contacts(contacts)
                for i, result in enumerate(validation_results):
                    original = contacts[i] if i < len(contacts) else {}
                    processed.append({
                        "original": original,
                        "verification": result.model_dump(),
                    })
            except Exception as e:
                logger.error(f"Error verifying contacts via Linkup: {e}")
                # Fallback to unverified contacts
                processed = [{"original": c} for c in contacts]

        # Enrich with Fullenrich
        enriched_contacts = []
        for contact in processed:
            try:
                if contact["original"].get("email"):
                    # Try to enrich as individual
                    profile = self.fullenrich.enrich_individual(
                        name=contact["original"].get("name"),
                        email=contact["original"].get("email"),
                        company=contact["original"].get("company"),
                    )
                    contact["enriched"] = profile.model_dump()
            except Exception as e:
                logger.warning(f"Could not enrich contact: {e}")

            enriched_contacts.append(contact)

        return enriched_contacts

    def get_employee_directory(self, company_domain: str) -> Dict[str, Any]:
        """
        Get employee directory from Linkup for a company.

        Args:
            company_domain: Company domain (e.g., 'google.com')

        Returns:
            Employee directory data
        """
        logger.info(f"Fetching employee directory for {company_domain}")
        try:
            directory = self.linkup.get_employee_directory(company_domain)
            return directory.model_dump()
        except Exception as e:
            logger.error(f"Error fetching employee directory: {e}")
            raise

    def search_company_employees(
        self,
        company_domain: str,
        department: Optional[str] = None,
        title_query: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for specific employees in a company.

        Args:
            company_domain: Company domain
            department: Optional department filter
            title_query: Optional job title search

        Returns:
            List of matching employees
        """
        logger.info(f"Searching employees at {company_domain}")
        try:
            employees = self.linkup.search_employees(
                company_domain=company_domain,
                department=department,
                title_query=title_query,
            )
            return employees
        except Exception as e:
            logger.error(f"Error searching employees: {e}")
            raise

    def detect_org_changes(
        self,
        company_domain: str,
        since_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Detect recent organization changes.

        Args:
            company_domain: Company domain
            since_date: Optional ISO date

        Returns:
            Organization change data
        """
        logger.info(f"Detecting organization changes for {company_domain}")
        try:
            changes = self.linkup.detect_organization_changes(
                company_domain=company_domain,
                since_date=since_date,
            )
            return changes
        except Exception as e:
            logger.error(f"Error detecting organization changes: {e}")
            raise

    def save_results(
        self,
        data: Dict[str, Any],
        filename: Optional[str] = None,
    ) -> str:
        """
        Save scraping results to JSON file.

        Args:
            data: Data to save
            filename: Optional filename (defaults to timestamp)

        Returns:
            Path to saved file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scrape_{timestamp}.json"

        filepath = self.output_dir / filename
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2, default=str)

        logger.info(f"Results saved to {filepath}")
        return str(filepath)

    def close(self):
        """Close all client connections."""
        self.fullenrich.close()
        self.linkup.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


def scrape_and_enrich_pipeline(
    urls: List[str],
    enrichment_type: str = "companies",
) -> Dict[str, Any]:
    """
    Complete pipeline: scrape URLs, extract data, enrich and verify.

    Args:
        urls: List of URLs to scrape
        enrichment_type: Type of enrichment ('companies' or 'contacts')

    Returns:
        Pipeline results dictionary
    """
    logger.info(f"Starting pipeline for {len(urls)} URLs")

    with DatabaseScraper() as scraper:
        results = {
            "timestamp": datetime.now().isoformat(),
            "urls_processed": len(urls),
            "enrichment_type": enrichment_type,
            "data": [],
        }

        for url in urls:
            try:
                # Scrape
                scraped_data = scraper.scrape_url(url)

                # Enrich based on type
                if enrichment_type == "companies":
                    enriched = scraper.enrich_scraped_companies(scraped_data)
                else:
                    enriched = scraper.verify_and_enrich_contacts(scraped_data)

                results["data"].extend(enriched)

            except Exception as e:
                logger.error(f"Error processing {url}: {e}")
                continue

        # Save results
        output_file = scraper.save_results(results)
        results["output_file"] = output_file

        return results
