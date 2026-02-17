"""
Basic example: Enriching company and individual data with Fullenrich.
"""

from clients import FullenrichClient

def enrich_company_example():
    """Example of enriching a single company."""
    client = FullenrichClient()

    # Enrich a company
    company = client.enrich_company(
        name="Tesla",
        website="https://www.tesla.com"
    )

    print("Company Enrichment Results:")
    print(f"  Name: {company.name}")
    print(f"  Industry: {company.industry}")
    print(f"  Size: {company.company_size}")
    print(f"  Revenue Estimate: {company.revenue_estimate}")
    print(f"  Technologies: {', '.join(company.technology_stack or [])}")

    client.close()


def bulk_enrich_example():
    """Example of enriching multiple companies."""
    client = FullenrichClient()

    companies = [
        {"name": "Tesla", "website": "tesla.com"},
        {"name": "SpaceX", "website": "spacex.com"},
        {"name": "Neuralink", "website": "neuralink.com"},
    ]

    enriched = client.bulk_enrich_companies(companies, batch_size=10)

    print("\nBulk Enrichment Results:")
    for result in enriched:
        print(f"  {result.name}: {result.industry}")

    client.close()


def enrich_individual_example():
    """Example of enriching an individual profile."""
    client = FullenrichClient()

    # Enrich an individual
    person = client.enrich_individual(
        name="Elon Musk",
        company="Tesla",
        linkedin_url="https://linkedin.com/in/elon-musk"
    )

    print("\nIndividual Enrichment Results:")
    print(f"  Name: {person.name}")
    print(f"  Title: {person.title}")
    print(f"  Company: {person.company}")
    print(f"  LinkedIn: {person.linkedin_profile}")
    print(f"  Skills: {', '.join(person.skills or [])}")

    client.close()


if __name__ == "__main__":
    print("Running Fullenrich enrichment examples...\n")

    try:
        enrich_company_example()
        bulk_enrich_example()
        enrich_individual_example()
    except Exception as e:
        print(f"Error: {e}")
