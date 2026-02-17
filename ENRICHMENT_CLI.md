# Enrichment Skill CLI Tool

The `enrichment_skill.py` script is a powerful command-line tool for enriching company and individual data using Fullenrich, and performing web searches with custom intents via Linkup.

## Installation

```bash
pip install -r requirements.txt
# .env is already configured with API keys
```

## Usage

### Basic Command Structure

```bash
python enrichment_skill.py [INPUT_OPTIONS] [ENRICHMENT_OPTIONS] [GENERAL_OPTIONS]
```

### Enriching Companies from File

Enrich companies from a CSV or JSON file:

```bash
# From CSV file
python enrichment_skill.py --companies sample_data/companies.csv

# From JSON file
python enrichment_skill.py --companies companies.json

# With web search
python enrichment_skill.py --companies companies.csv --search-intent "Last job posted on internet"
```

**Required columns/fields:** `name`
**Optional columns/fields:** `website`, `domain`

### Enriching Individuals from File

Enrich individual profiles from a CSV or JSON file:

```bash
# From CSV file
python enrichment_skill.py --contacts sample_data/individuals.json

# From JSON file
python enrichment_skill.py --contacts contacts.json

# With web search
python enrichment_skill.py --contacts contacts.json --search-intent "Recent achievements"
```

**Required columns/fields:** `name`
**Optional columns/fields:** `email`, `company`, `linkedin_url`

### Web Search with Custom Intent

Perform web searches with custom intents via Linkup:

```bash
python enrichment_skill.py --web-search queries.csv --search-intent "Last job posted on internet"
```

**Required columns/fields:** `query` or `name`
**Optional columns/fields:** `domain`

### Single Company Enrichment

Enrich a single company from command line:

```bash
python enrichment_skill.py --company "Acme Corp"

# With website/domain
python enrichment_skill.py --company "Tesla" --website https://www.tesla.com

python enrichment_skill.py --company "Google" --domain google.com
```

### Single Individual Enrichment

Enrich a single individual from command line:

```bash
python enrichment_skill.py --individual "John Doe"

# With additional information
python enrichment_skill.py --individual "Jane Smith" --email jane@company.com --company "Acme Corp"

# With LinkedIn profile
python enrichment_skill.py --individual "Bob Johnson" --linkedin https://linkedin.com/in/bobjohnson
```

## Input File Formats

### CSV Format

Companies CSV:
```csv
name,website,domain
Tesla,https://www.tesla.com,tesla.com
SpaceX,https://www.spacex.com,spacex.com
```

Individuals CSV:
```csv
name,email,company,linkedin_url
Alice Johnson,alice@company.com,Acme Corp,https://linkedin.com/in/alice
Bob Smith,bob@company.com,TechStart,https://linkedin.com/in/bob
```

### JSON Format

Companies JSON:
```json
[
  {"name": "Tesla", "website": "https://www.tesla.com", "domain": "tesla.com"},
  {"name": "SpaceX", "website": "https://www.spacex.com", "domain": "spacex.com"}
]
```

Individuals JSON:
```json
[
  {"name": "Alice", "email": "alice@company.com", "company": "Acme Corp"},
  {"name": "Bob", "email": "bob@company.com", "company": "TechStart"}
]
```

## Output

Results are saved as JSON files in the output directory with timestamps:

```
output/
├── enriched_companies_20240217_143022.json
├── enriched_individuals_20240217_143045.json
└── verified_contacts_20240217_143101.json
```

### Output Structure

#### Companies Enrichment

```json
{
  "timestamp": "2024-02-17T14:30:22.123456",
  "type": "companies",
  "total": 3,
  "succeeded": 3,
  "failed": 0,
  "data": [
    {
      "original": {
        "name": "Tesla",
        "website": "https://www.tesla.com"
      },
      "enriched": {
        "name": "Tesla",
        "industry": "Automotive",
        "company_size": "10000-50000",
        "revenue_estimate": "$1-5B",
        "technology_stack": ["AWS", "Python", "Docker"],
        "funding_rounds": [...],
        "investors": [...]
      }
    }
  ]
}
```

#### Individuals Enrichment with Web Search

```json
{
  "timestamp": "2024-02-17T14:30:45.123456",
  "type": "individuals",
  "total": 3,
  "succeeded": 3,
  "failed": 0,
  "searched": 2,
  "data": [
    {
      "original": {
        "name": "Alice Johnson",
        "email": "alice@company.com",
        "company": "Acme Corp"
      },
      "enriched": {
        "name": "Alice Johnson",
        "title": "Product Manager",
        "company": "Acme Corp",
        "email": "alice@company.com",
        "linkedin_profile": "https://linkedin.com/in/alice-johnson",
        "skills": ["Product Management", "Analytics", "Python"],
        "experience": [...]
      },
      "web_search": {
        "query": "Alice Johnson",
        "intent": "Last job posted on internet",
        "results": [...],
        "total_results": 245,
        "search_metadata": {...}
      }
    }
  ]
}
```

#### Web Search Results

```json
{
  "timestamp": "2024-02-17T14:31:01.123456",
  "type": "web_search",
  "total": 5,
  "succeeded": 5,
  "failed": 0,
  "data": [
    {
      "query": {
        "query": "Acme Corp",
        "domain": "acmecorp.com"
      },
      "results": {
        "query": "Acme Corp",
        "intent": "Last job posted on internet",
        "results": [
          {
            "title": "Acme Corp Hiring: Senior Engineer",
            "url": "https://acmecorp.com/careers/...",
            "snippet": "We are hiring a Senior Engineer...",
            "date": "2024-02-15"
          }
        ],
        "total_results": 542,
        "search_metadata": {
          "search_time_ms": 245
        }
      }
    }
  ]
}
```

## Options

### Input Options (mutually exclusive, required)

| Option | Description |
|--------|-------------|
| `--companies FILE` | CSV or JSON file with companies to enrich |
| `--contacts FILE` | CSV or JSON file with individuals to enrich |
| `--web-search FILE` | CSV or JSON file with queries to search |
| `--company NAME` | Single company name to enrich |
| `--individual NAME` | Single individual name to enrich |

### Enrichment Options

| Option | Description |
|--------|-------------|
| `--website URL` | Website for single company enrichment |
| `--domain DOMAIN` | Domain for single company enrichment |
| `--email EMAIL` | Email for individual enrichment |
| `--linkedin URL` | LinkedIn URL for individual enrichment |
| `--search-intent INTENT` | Custom intent for web search (e.g., "Last job posted on internet") |

### General Options

| Option | Description |
|--------|-------------|
| `--output-dir DIR` | Output directory (default: `./output`) |
| `-v, --verbose` | Enable verbose logging for debugging |
| `-h, --help` | Show help message |

## Examples

### Example 1: Basic Company Enrichment

```bash
python enrichment_skill.py --companies sample_data/companies.csv
```

**Output:**
```
Loading CSV file: sample_data/companies.csv
Loaded 5 records from CSV
Enriching 5 companies
✓ Enriched 5/5 companies
  Results: output/enriched_companies_20240217_143022.json
```

### Example 2: Enrich with Web Search

```bash
python enrichment_skill.py --contacts sample_data/individuals.json --search-intent "Last job posted on internet"
```

**Output:**
```
Loading JSON file: sample_data/individuals.json
Loaded 3 records from JSON
Enriching 3 individuals
✓ Enriched 3/3 individuals
  Searched: 3
  Results: output/enriched_individuals_20240217_143045.json
```

### Example 3: Web Search with Custom Intent

```bash
python enrichment_skill.py --web-search queries.csv --search-intent "Recent company announcements"
```

**Output:**
```
Loading CSV file: queries.csv
Loaded 5 records from CSV
Searching web for 5 queries
✓ Searched 5/5 queries
  Intent: Recent company announcements
  Results: output/web_search_results_20240217_143101.json
```

### Example 4: Single Company Enrichment

```bash
python enrichment_skill.py --company "Tesla" --website https://www.tesla.com
```

**Output:**
```
Enriching single company: Tesla
✓ Company enriched successfully
  Name: Tesla
  Industry: Automotive
  Size: 10000-50000
  Revenue: $1-5B
```

### Example 5: Single Individual Enrichment

```bash
python enrichment_skill.py --individual "Elon Musk" --company "Tesla"
```

**Output:**
```
Enriching single individual: Elon Musk
✓ Individual enriched successfully
  Name: Elon Musk
  Title: CEO
  Company: Tesla
  Email: contact@example.com
```

### Example 6: Verbose Logging

```bash
python enrichment_skill.py --companies companies.csv -v
```

Shows detailed debug information for troubleshooting.

## Integration with Scripts

The CLI tool can also be imported and used in Python scripts:

```python
from enrichment_skill import EnrichmentSkillCLI

cli = EnrichmentSkillCLI(output_dir="./my_output")

# Enrich companies
companies = [
    {"name": "Tesla", "website": "tesla.com"},
    {"name": "SpaceX", "website": "spacex.com"},
]
results = cli.enrich_companies(companies, verify_contacts=True)
output_file = cli.save_results(results, "my_enrichment")

cli.close()
```

## Troubleshooting

### API Key Not Set

```
ValueError: FULLENRICH_API_KEY environment variable is required
```

**Solution:** API keys should be configured in `.env`. Verify that:
```bash
# Check that .env exists
cat .env

# Verify FULLENRICH_API_KEY and LINKUP_API_KEY are set
grep -E "FULLENRICH_API_KEY|LINKUP_API_KEY" .env
```

### File Not Found

```
FileNotFoundError: [Errno 2] No such file or directory: 'companies.csv'
```

**Solution:** Use correct file path:
```bash
python enrichment_skill.py --companies /path/to/companies.csv
```

### Invalid File Format

```
Error: Unsupported file format. Use .csv or .json
```

**Solution:** Use `.csv` or `.json` file extensions:
```bash
# Good
python enrichment_skill.py --companies data.csv

# Bad
python enrichment_skill.py --companies data.txt
```

### Connection Errors

Enable verbose mode to see detailed error messages:

```bash
python enrichment_skill.py --companies data.csv -v
```

## Performance Tips

1. **Batch Processing**: Use file-based enrichment for better performance than single items
2. **Selective Verification**: Only use `--verify` when needed (slower due to API calls)
3. **Output Organization**: Use `--output-dir` to organize results by project
4. **Verbose Mode**: Use `-v` only when debugging

## Rate Limiting

The CLI respects API rate limits. If you exceed limits:
- Reduce batch sizes by splitting files
- Wait before retrying
- Check API documentation for rate limit information

## Data Privacy

- API keys are stored in `.env` (never commit this file)
- Results are saved locally in the output directory
- No data is cached or retained after processing
- Always review output files for sensitive information
