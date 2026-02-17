# Database Scraping with Linkup & Fullenrich Integration Guide

This guide explains how to use the integrated database scraping skill with Linkup (MCP) and Fullenrich (API) for data enrichment and verification.

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Copy `.env.example` to `.env` and add your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```
FULLENRICH_API_KEY=your_actual_key_here
LINKUP_API_KEY=your_actual_key_here
```

### 3. Set Up Claude Code Integration

Add the Linkup MCP server to your Claude Code configuration:

```bash
# Copy claude_config.json to your Claude Code config directory
cp claude_config.json ~/.claude/config/skills-hexa-gtm.json
```

Or manually add to your `~/.claude/config.json`:

```json
{
  "mcpServers": {
    "linkup": {
      "command": "python",
      "args": ["-m", "mcp_servers.linkup"],
      "env": {
        "LINKUP_API_KEY": "${LINKUP_API_KEY}",
        "LINKUP_API_BASE_URL": "https://api.linkup.com"
      }
    }
  }
}
```

## Usage Examples

### 1. Simple Company Enrichment

```python
from clients import FullenrichClient

# Create client
client = FullenrichClient()

# Enrich a single company
company = client.enrich_company(
    name="Acme Corp",
    website="www.acmecorp.com"
)

print(f"Company: {company.name}")
print(f"Industry: {company.industry}")
print(f"Size: {company.company_size}")
print(f"Tech Stack: {company.technology_stack}")
```

### 2. Bulk Company Enrichment

```python
from clients import FullenrichClient

client = FullenrichClient()

companies = [
    {"name": "Company A", "website": "companya.com"},
    {"name": "Company B", "website": "companyb.com"},
    {"name": "Company C", "website": "companyc.com"},
]

enriched = client.bulk_enrich_companies(companies)

for company in enriched:
    print(f"{company.name}: {company.industry}")
```

### 3. Contact Verification with Linkup

```python
from mcp_servers.linkup import LinkupMCPServer

linkup = LinkupMCPServer()

# Validate email
result = linkup.validate_email("john.doe@company.com")
print(f"Email valid: {result.is_valid}")
print(f"Deliverable: {result.deliverable}")
print(f"Confidence: {result.confidence_score}")

# Validate phone
result = linkup.validate_phone("+1-555-123-4567", country_code="US")
print(f"Phone valid: {result.is_valid}")
```

### 4. Batch Contact Verification

```python
from mcp_servers.linkup import LinkupMCPServer

linkup = LinkupMCPServer()

contacts = [
    {"email": "alice@company.com", "phone": "+1-555-111-1111"},
    {"email": "bob@company.com", "phone": "+1-555-222-2222"},
    {"email": "carol@company.com", "phone": "+1-555-333-3333"},
]

results = linkup.verify_contacts(contacts)
for result in results:
    print(f"Email: {result.email}, Valid: {result.is_valid}")
```

### 5. Employee Directory Lookup

```python
from mcp_servers.linkup import LinkupMCPServer

linkup = LinkupMCPServer()

# Get employee directory for a company
directory = linkup.get_employee_directory("google.com")
print(f"Company: {directory.company_name}")
print(f"Employee count: {directory.employee_count}")
print(f"Number of employees in directory: {len(directory.employees)}")
```

### 6. Search Employees by Title

```python
from mcp_servers.linkup import LinkupMCPServer

linkup = LinkupMCPServer()

# Search for specific job titles
engineers = linkup.search_employees(
    company_domain="google.com",
    title_query="engineer",
    department="Engineering"
)

print(f"Found {len(engineers)} engineers")
for emp in engineers:
    print(f"  {emp['name']} - {emp['title']}")
```

### 7. Detect Organization Changes

```python
from mcp_servers.linkup import LinkupMCPServer

linkup = LinkupMCPServer()

# Get recent hiring/departures
changes = linkup.detect_organization_changes(
    company_domain="google.com",
    since_date="2024-01-01"
)

print(f"New hires: {changes.get('new_hires', [])}")
print(f"Departures: {changes.get('departures', [])}")
print(f"Promotions: {changes.get('promotions', [])}")
```

### 8. Complete Scraping Pipeline

```python
from scrapers import scrape_and_enrich_pipeline

urls = [
    "https://example.com/companies/",
    "https://example.com/competitors/",
]

results = scrape_and_enrich_pipeline(
    urls=urls,
    enrichment_type="companies"
)

print(f"Processed {results['urls_processed']} URLs")
print(f"Results saved to: {results['output_file']}")
```

### 9. Custom Database Scraper

```python
from scrapers import DatabaseScraper
import json

with DatabaseScraper() as scraper:
    # Scrape company data
    companies = scraper.scrape_url(
        url="https://directory.example.com/companies",
        selector=".company-item"
    )

    # Enrich companies
    enriched = scraper.enrich_scraped_companies(companies)

    # Verify and enrich contacts
    contacts = [
        {"name": "John Doe", "email": "john@example.com"},
        {"name": "Jane Smith", "email": "jane@example.com"},
    ]
    verified = scraper.verify_and_enrich_contacts(contacts)

    # Save results
    output_file = scraper.save_results({
        "companies": enriched,
        "contacts": verified,
    })

    print(f"Results saved to: {output_file}")
```

### 10. Individual Profile Enrichment

```python
from clients import FullenrichClient

client = FullenrichClient()

# Enrich individual profile
person = client.enrich_individual(
    name="Jane Doe",
    email="jane.doe@company.com",
    company="Acme Corp",
    linkedin_url="https://linkedin.com/in/janedoe"
)

print(f"Name: {person.name}")
print(f"Title: {person.title}")
print(f"Company: {person.company}")
print(f"Skills: {person.skills}")
print(f"Experience: {person.experience}")
```

## Claude Code Integration

Once configured, you can use Linkup tools directly in Claude Code:

```
/use-mcp linkup
```

Available Linkup MCP tools:
- `validate_email` - Validate email addresses
- `validate_phone` - Validate phone numbers
- `verify_contacts_batch` - Batch verify multiple contacts
- `get_employee_directory` - Get company employee directory
- `search_employees` - Search for employees
- `detect_organization_changes` - Track hiring/departures

## API Documentation

### Fullenrich API Endpoints

- `POST /v1/companies/enrich` - Enrich single company
- `POST /v1/individuals/enrich` - Enrich single individual
- `POST /v1/companies/bulk-enrich` - Bulk enrich companies
- `POST /v1/individuals/bulk-enrich` - Bulk enrich individuals
- `GET /v1/companies/by-domain` - Get company by domain

### Linkup API Endpoints

- `POST /v1/contacts/validate-email` - Validate email
- `POST /v1/contacts/validate-phone` - Validate phone
- `POST /v1/contacts/batch-verify` - Batch verify contacts
- `GET /v1/companies/employee-directory` - Get employee directory
- `GET /v1/companies/search-employees` - Search employees
- `GET /v1/companies/changes` - Detect organization changes

## Error Handling

All clients include error handling:

```python
from clients import FullenrichClient

client = FullenrichClient()

try:
    company = client.enrich_company(name="Acme Corp")
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"API error: {e}")
```

## Output Format

Results are returned as Pydantic models with dictionaries available via `.model_dump()`:

```python
company = client.enrich_company(name="Acme Corp")

# Access as object properties
print(company.name)
print(company.industry)

# Export as dictionary
data = company.model_dump()
json.dumps(data)
```

## Rate Limiting & Performance

- Default timeout: 30 seconds (configurable via `REQUEST_TIMEOUT` env var)
- Default retries: 3 attempts (configurable via `MAX_RETRIES` env var)
- Bulk operations batch requests automatically
- Results automatically saved with timestamps

## Troubleshooting

### "FULLENRICH_API_KEY environment variable is required"

Make sure you've set up your `.env` file:

```bash
cp .env.example .env
# Edit .env with your actual API keys
```

### Connection errors

Check that:
1. API keys are valid
2. Network connectivity is available
3. API endpoints are accessible
4. Proxy/firewall settings if behind corporate network

### Timeout errors

Increase timeout:

```bash
REQUEST_TIMEOUT=60 python your_script.py
```

## Performance Tips

1. **Use bulk operations** for multiple records
2. **Batch verify contacts** instead of one-by-one
3. **Cache results** to avoid re-processing
4. **Use employee search** with filters to reduce results
5. **Monitor API usage** to stay within rate limits
