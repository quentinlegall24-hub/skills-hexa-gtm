"""
Linkup example: Contact verification and employee directory lookup.
"""

from mcp_servers.linkup import LinkupMCPServer


def validate_contacts_example():
    """Example of validating email and phone contacts."""
    linkup = LinkupMCPServer()

    print("Contact Validation Examples:\n")

    # Validate email
    print("1. Email Validation:")
    result = linkup.validate_email("test@example.com")
    print(f"   Email: {result.email}")
    print(f"   Valid: {result.is_valid}")
    print(f"   Deliverable: {result.deliverable}")
    print(f"   Confidence: {result.confidence_score}")

    # Validate phone
    print("\n2. Phone Validation:")
    result = linkup.validate_phone("+1-555-123-4567", country_code="US")
    print(f"   Phone: test_phone")
    print(f"   Valid: {result.is_valid}")
    print(f"   Confidence: {result.confidence_score}")

    linkup.close()


def batch_verify_example():
    """Example of batch verifying multiple contacts."""
    linkup = LinkupMCPServer()

    print("\n3. Batch Contact Verification:")

    contacts = [
        {"email": "alice@acme.com", "phone": "+1-555-111-1111"},
        {"email": "bob@acme.com", "phone": "+1-555-222-2222"},
        {"email": "carol@acme.com", "phone": "+1-555-333-3333"},
    ]

    results = linkup.verify_contacts(contacts)

    print(f"   Verified {len(results)} contacts:")
    for i, result in enumerate(results):
        status = "✓" if result.is_valid else "✗"
        print(f"   {status} Contact {i+1}: Valid={result.is_valid}")

    linkup.close()


def employee_directory_example():
    """Example of getting employee directory for a company."""
    linkup = LinkupMCPServer()

    print("\n4. Employee Directory Lookup:")

    # Get employee directory
    directory = linkup.get_employee_directory("google.com")

    print(f"   Company: {directory.company_name}")
    print(f"   Domain: {directory.domain}")
    print(f"   Employee Count: {directory.employee_count}")
    print(f"   Departments: {', '.join(directory.departments or [])}")
    print(f"   Directory Size: {len(directory.employees)} employees")

    linkup.close()


def search_employees_example():
    """Example of searching for specific employees."""
    linkup = LinkupMCPServer()

    print("\n5. Search Employees by Title:")

    # Search for engineers
    engineers = linkup.search_employees(
        company_domain="google.com",
        title_query="engineer",
        department="Engineering"
    )

    print(f"   Found {len(engineers)} engineers:")
    for emp in engineers[:3]:  # Show first 3
        print(f"   - {emp.get('name', 'N/A')}: {emp.get('title', 'N/A')}")
    if len(engineers) > 3:
        print(f"   ... and {len(engineers) - 3} more")

    linkup.close()


def detect_changes_example():
    """Example of detecting organization changes."""
    linkup = LinkupMCPServer()

    print("\n6. Detect Organization Changes:")

    # Get recent changes
    changes = linkup.detect_organization_changes(
        company_domain="google.com",
        since_date="2024-01-01"
    )

    print(f"   New Hires: {len(changes.get('new_hires', []))}")
    print(f"   Departures: {len(changes.get('departures', []))}")
    print(f"   Promotions: {len(changes.get('promotions', []))}")
    print(f"   Titles Changed: {len(changes.get('title_changes', []))}")

    linkup.close()


if __name__ == "__main__":
    print("Running Linkup verification examples...\n")

    try:
        validate_contacts_example()
        batch_verify_example()
        employee_directory_example()
        search_employees_example()
        detect_changes_example()
        print("\n✓ All examples completed successfully!")
    except Exception as e:
        print(f"Error: {e}")
