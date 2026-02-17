"""
Complete scraping pipeline example: Scrape, enrich, and verify data.
"""

from scrapers import DatabaseScraper, scrape_and_enrich_pipeline
import json


def simple_scrape_example():
    """Example of simple web scraping."""
    print("Example 1: Simple Web Scraping\n")

    with DatabaseScraper() as scraper:
        # Scrape company listings
        data = scraper.scrape_url(
            url="https://directory.example.com/companies",
            selector=".company-card"
        )

        print(f"Scraped {len(data)} company cards")
        for item in data[:2]:  # Show first 2
            print(f"  - {item.get('text', 'N/A')[:50]}...")

        scraper.save_results({"scraped_companies": data}, "example_scrape.json")


def enrich_companies_example():
    """Example of enriching scraped company data."""
    print("\nExample 2: Enrich Scraped Companies\n")

    with DatabaseScraper() as scraper:
        # Sample scraped data
        companies = [
            {"name": "Acme Corp", "website": "acmecorp.com"},
            {"name": "TechStart Inc", "website": "techstart.com"},
        ]

        # Enrich companies
        enriched = scraper.enrich_scraped_companies(companies)

        print(f"Enriched {len(enriched)} companies")
        for result in enriched:
            original = result["original"]
            enriched_data = result["enriched"]
            print(f"  - {original.get('name')}: {enriched_data.get('industry', 'Unknown')}")

        scraper.save_results(enriched, "enriched_companies.json")


def verify_contacts_example():
    """Example of verifying and enriching contacts."""
    print("\nExample 3: Verify & Enrich Contacts\n")

    with DatabaseScraper() as scraper:
        # Sample contacts
        contacts = [
            {"name": "Alice Johnson", "email": "alice@example.com", "company": "Acme Corp"},
            {"name": "Bob Smith", "email": "bob@example.com", "company": "TechStart"},
            {"name": "Carol Davis", "email": "carol@example.com", "company": "Acme Corp"},
        ]

        # Verify and enrich
        verified = scraper.verify_and_enrich_contacts(contacts)

        print(f"Verified {len(verified)} contacts")
        for result in verified:
            if result.get("verification"):
                status = "✓" if result["verification"]["is_valid"] else "✗"
                print(f"  {status} {result['original'].get('name')}")
            else:
                print(f"  ? {result['original'].get('name')}")

        scraper.save_results(verified, "verified_contacts.json")


def employee_directory_example():
    """Example of fetching employee directories."""
    print("\nExample 4: Employee Directory Lookup\n")

    with DatabaseScraper() as scraper:
        # Get employee directory
        directory = scraper.get_employee_directory("google.com")

        print(f"Company: {directory['company_name']}")
        print(f"Employee Count: {directory.get('employee_count', 'N/A')}")
        print(f"Employees in Directory: {len(directory.get('employees', []))}")

        scraper.save_results(directory, "google_employees.json")


def search_employees_example():
    """Example of searching for specific employees."""
    print("\nExample 5: Search Employees by Title\n")

    with DatabaseScraper() as scraper:
        # Search for sales engineers
        employees = scraper.search_company_employees(
            company_domain="salesforce.com",
            department="Sales",
            title_query="engineer"
        )

        print(f"Found {len(employees)} Sales Engineers at Salesforce")
        for emp in employees[:3]:
            print(f"  - {emp.get('name', 'N/A')}: {emp.get('title', 'N/A')}")


def detect_changes_example():
    """Example of detecting organization changes."""
    print("\nExample 6: Detect Organization Changes\n")

    with DatabaseScraper() as scraper:
        # Detect recent changes
        changes = scraper.detect_org_changes(
            company_domain="microsoft.com",
            since_date="2024-01-01"
        )

        print(f"Recent changes at Microsoft since 2024-01-01:")
        print(f"  New Hires: {len(changes.get('new_hires', []))}")
        print(f"  Departures: {len(changes.get('departures', []))}")
        print(f"  Promotions: {len(changes.get('promotions', []))}")


def complete_pipeline_example():
    """Example of complete scraping and enrichment pipeline."""
    print("\nExample 7: Complete Pipeline\n")

    urls = [
        "https://crunchbase.com/companies",
        "https://techcrunch.com/startups",
    ]

    results = scrape_and_enrich_pipeline(
        urls=urls,
        enrichment_type="companies"
    )

    print(f"Pipeline Results:")
    print(f"  URLs Processed: {results['urls_processed']}")
    print(f"  Enrichment Type: {results['enrichment_type']}")
    print(f"  Total Items: {len(results['data'])}")
    print(f"  Output File: {results['output_file']}")


def advanced_scraping_example():
    """Example of advanced scraping with custom processing."""
    print("\nExample 8: Advanced Scraping with Processing\n")

    with DatabaseScraper() as scraper:
        # Scrape multiple pages
        all_data = []

        for page in range(1, 3):
            url = f"https://directory.example.com/companies?page={page}"
            data = scraper.scrape_url(url, selector=".company-item")
            all_data.extend(data)
            print(f"  Scraped page {page}: {len(data)} items")

        # Extract company names and websites
        companies = []
        for item in all_data:
            # Parse extracted data into structured format
            companies.append({
                "name": item.get("text", "Unknown"),
                "source": "directory",
            })

        # Enrich companies
        if companies:
            enriched = scraper.enrich_scraped_companies(companies)
            print(f"\nEnriched {len(enriched)} companies")

            # Save results
            scraper.save_results(
                {
                    "total_scraped": len(all_data),
                    "companies_enriched": len(enriched),
                    "enrichment_data": enriched,
                },
                "advanced_scraping_results.json"
            )


if __name__ == "__main__":
    print("=" * 60)
    print("Database Scraping Pipeline Examples")
    print("=" * 60)

    try:
        simple_scrape_example()
        enrich_companies_example()
        verify_contacts_example()
        employee_directory_example()
        search_employees_example()
        detect_changes_example()
        complete_pipeline_example()
        advanced_scraping_example()

        print("\n" + "=" * 60)
        print("✓ All examples completed successfully!")
        print("Check the 'data/scrapes' directory for output files.")
        print("=" * 60)

    except Exception as e:
        print(f"Error running examples: {e}")
        import traceback
        traceback.print_exc()
