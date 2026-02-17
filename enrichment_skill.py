#!/usr/bin/env python3
"""
Enrichment Skill CLI Tool

Main entry point for enriching company and individual data using Fullenrich and Linkup.
Supports CSV, JSON, and direct command-line input.

Usage:
    python enrichment_skill.py --companies data.csv
    python enrichment_skill.py --contacts data.json
    python enrichment_skill.py --company "Acme Corp" --website acmecorp.com
"""

import argparse
import csv
import json
import logging
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from clients import FullenrichClient
from mcp_servers.linkup import LinkupMCPServer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EnrichmentSkillCLI:
    """Command-line interface for the enrichment skill."""

    def __init__(self, output_dir: str = "./output"):
        """Initialize the CLI tool."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.fullenrich = FullenrichClient()
        self.linkup = LinkupMCPServer()

    def load_csv(self, filepath: str) -> List[Dict[str, str]]:
        """Load data from CSV file."""
        logger.info(f"Loading CSV file: {filepath}")
        data = []
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)
        logger.info(f"Loaded {len(data)} records from CSV")
        return data

    def load_json(self, filepath: str) -> List[Dict[str, Any]]:
        """Load data from JSON file."""
        logger.info(f"Loading JSON file: {filepath}")
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if not isinstance(data, list):
            data = [data]
        logger.info(f"Loaded {len(data)} records from JSON")
        return data

    def save_results(self, data: Dict[str, Any], filename: str) -> str:
        """Save results to JSON file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.output_dir / f"{filename}_{timestamp}.json"

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)

        logger.info(f"Results saved to: {output_file}")
        return str(output_file)

    def enrich_companies(
        self,
        companies: List[Dict[str, str]],
        search_intent: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Enrich company data."""
        logger.info(f"Enriching {len(companies)} companies")

        results = {
            "timestamp": datetime.now().isoformat(),
            "type": "companies",
            "total": len(companies),
            "succeeded": 0,
            "failed": 0,
            "searched": 0,
            "data": [],
        }

        for i, company in enumerate(companies, 1):
            try:
                logger.debug(f"Enriching company {i}/{len(companies)}: {company.get('name')}")

                profile = self.fullenrich.enrich_company(
                    name=company.get("name"),
                    website=company.get("website"),
                    domain=company.get("domain"),
                )

                enriched_data = {
                    "original": company,
                    "enriched": profile.model_dump(),
                }

                # Optionally search web with custom intent
                if search_intent and company.get("name"):
                    try:
                        search_results = self.linkup.web_search(
                            query=company.get("name"),
                            intent=search_intent,
                            company_domain=company.get("domain"),
                            max_results=5,
                        )
                        enriched_data["web_search"] = search_results.model_dump()
                        results["searched"] += 1
                    except Exception as e:
                        logger.warning(f"Could not search web for {company.get('name')}: {e}")

                results["data"].append(enriched_data)
                results["succeeded"] += 1

            except Exception as e:
                logger.error(f"Error enriching company {company.get('name')}: {e}")
                results["failed"] += 1
                results["data"].append({
                    "original": company,
                    "error": str(e),
                })

        return results

    def enrich_individuals(
        self,
        individuals: List[Dict[str, str]],
        search_intent: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Enrich individual profile data."""
        logger.info(f"Enriching {len(individuals)} individuals")

        results = {
            "timestamp": datetime.now().isoformat(),
            "type": "individuals",
            "total": len(individuals),
            "succeeded": 0,
            "failed": 0,
            "searched": 0,
            "data": [],
        }

        for i, individual in enumerate(individuals, 1):
            try:
                logger.debug(f"Enriching individual {i}/{len(individuals)}: {individual.get('name')}")

                profile = self.fullenrich.enrich_individual(
                    name=individual.get("name"),
                    email=individual.get("email"),
                    company=individual.get("company"),
                    linkedin_url=individual.get("linkedin_url"),
                )

                enriched_data = {
                    "original": individual,
                    "enriched": profile.model_dump(),
                }

                # Optionally search web with custom intent
                if search_intent and individual.get("name"):
                    try:
                        search_results = self.linkup.web_search(
                            query=individual.get("name"),
                            intent=search_intent,
                            max_results=5,
                        )
                        enriched_data["web_search"] = search_results.model_dump()
                        results["searched"] += 1
                    except Exception as e:
                        logger.warning(f"Could not search web for {individual.get('name')}: {e}")

                results["data"].append(enriched_data)
                results["succeeded"] += 1

            except Exception as e:
                logger.error(f"Error enriching individual {individual.get('name')}: {e}")
                results["failed"] += 1
                results["data"].append({
                    "original": individual,
                    "error": str(e),
                })

        return results

    def web_search(
        self,
        queries: List[Dict[str, str]],
        intent: str,
    ) -> Dict[str, Any]:
        """Perform web searches with custom intent."""
        logger.info(f"Searching web for {len(queries)} queries")

        results = {
            "timestamp": datetime.now().isoformat(),
            "type": "web_search",
            "total": len(queries),
            "succeeded": 0,
            "failed": 0,
            "data": [],
        }

        for i, query_item in enumerate(queries, 1):
            try:
                query = query_item.get("query") or query_item.get("name")
                logger.debug(f"Searching web {i}/{len(queries)}: {query}")

                search_results = self.linkup.web_search(
                    query=query,
                    intent=intent,
                    company_domain=query_item.get("domain"),
                    max_results=10,
                )

                results["data"].append({
                    "query": query_item,
                    "results": search_results.model_dump(),
                })
                results["succeeded"] += 1

            except Exception as e:
                logger.error(f"Error searching web for {query_item}: {e}")
                results["failed"] += 1
                results["data"].append({
                    "query": query_item,
                    "error": str(e),
                })

        return results

    def enrich_single_company(
        self,
        name: str,
        website: Optional[str] = None,
        domain: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Enrich a single company."""
        logger.info(f"Enriching single company: {name}")

        try:
            profile = self.fullenrich.enrich_company(
                name=name,
                website=website,
                domain=domain,
            )

            results = {
                "timestamp": datetime.now().isoformat(),
                "type": "single_company",
                "success": True,
                "data": profile.model_dump(),
            }

        except Exception as e:
            logger.error(f"Error enriching company: {e}")
            results = {
                "timestamp": datetime.now().isoformat(),
                "type": "single_company",
                "success": False,
                "error": str(e),
            }

        return results

    def enrich_single_individual(
        self,
        name: str,
        email: Optional[str] = None,
        company: Optional[str] = None,
        linkedin_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Enrich a single individual."""
        logger.info(f"Enriching single individual: {name}")

        try:
            profile = self.fullenrich.enrich_individual(
                name=name,
                email=email,
                company=company,
                linkedin_url=linkedin_url,
            )

            results = {
                "timestamp": datetime.now().isoformat(),
                "type": "single_individual",
                "success": True,
                "data": profile.model_dump(),
            }

        except Exception as e:
            logger.error(f"Error enriching individual: {e}")
            results = {
                "timestamp": datetime.now().isoformat(),
                "type": "single_individual",
                "success": False,
                "error": str(e),
            }

        return results

    def close(self):
        """Close API connections."""
        self.fullenrich.close()
        self.linkup.close()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Enrichment Skill CLI - Enrich company and individual data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Enrich companies from CSV
  %(prog)s --companies companies.csv

  # Enrich individuals with web search
  %(prog)s --contacts people.json --search-intent "Last job posted on internet"

  # Web search queries
  %(prog)s --web-search queries.csv --search-intent "Recent company news"

  # Enrich single company
  %(prog)s --company "Acme Corp" --website acmecorp.com

  # Set verbosity
  %(prog)s --companies data.csv -v
        """
    )

    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        '--companies',
        type=str,
        help='CSV or JSON file with companies (requires "name" column/field)'
    )
    input_group.add_argument(
        '--contacts',
        type=str,
        help='CSV or JSON file with individuals (requires "name" column/field)'
    )
    input_group.add_argument(
        '--web-search',
        type=str,
        help='CSV or JSON file with queries to search (requires "query" or "name" column/field)'
    )
    input_group.add_argument(
        '--company',
        type=str,
        help='Single company name to enrich'
    )
    input_group.add_argument(
        '--individual',
        type=str,
        help='Single individual name to enrich'
    )

    # Company options
    parser.add_argument(
        '--website',
        type=str,
        help='Website for single company enrichment'
    )
    parser.add_argument(
        '--domain',
        type=str,
        help='Domain for single company enrichment'
    )

    # Individual options
    parser.add_argument(
        '--email',
        type=str,
        help='Email for single individual enrichment'
    )
    parser.add_argument(
        '--linkedin',
        type=str,
        help='LinkedIn URL for individual enrichment'
    )

    # General options
    parser.add_argument(
        '--search-intent',
        type=str,
        help='Custom intent for web search (e.g., "Last job posted on internet")'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='./output',
        help='Directory for output files (default: ./output)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Set log level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Initialize CLI
    cli = EnrichmentSkillCLI(output_dir=args.output_dir)

    try:
        # Process companies from file
        if args.companies:
            file_path = args.companies

            if file_path.endswith('.csv'):
                companies = cli.load_csv(file_path)
            elif file_path.endswith('.json'):
                companies = cli.load_json(file_path)
            else:
                logger.error("Unsupported file format. Use .csv or .json")
                sys.exit(1)

            results = cli.enrich_companies(companies, search_intent=args.search_intent)
            output_file = cli.save_results(results, "enriched_companies")

            print(f"\n✓ Enriched {results['succeeded']}/{results['total']} companies")
            if args.search_intent:
                print(f"  Searched: {results['searched']}")
            print(f"  Results: {output_file}\n")

        # Process individuals from file
        elif args.contacts:
            file_path = args.contacts

            if file_path.endswith('.csv'):
                individuals = cli.load_csv(file_path)
            elif file_path.endswith('.json'):
                individuals = cli.load_json(file_path)
            else:
                logger.error("Unsupported file format. Use .csv or .json")
                sys.exit(1)

            results = cli.enrich_individuals(individuals, search_intent=args.search_intent)
            output_file = cli.save_results(results, "enriched_individuals")

            print(f"\n✓ Enriched {results['succeeded']}/{results['total']} individuals")
            if args.search_intent:
                print(f"  Searched: {results['searched']}")
            print(f"  Results: {output_file}\n")

        # Web search from file
        elif args.web_search:
            if not args.search_intent:
                logger.error("--search-intent is required for web searches")
                sys.exit(1)

            file_path = args.web_search

            if file_path.endswith('.csv'):
                queries = cli.load_csv(file_path)
            elif file_path.endswith('.json'):
                queries = cli.load_json(file_path)
            else:
                logger.error("Unsupported file format. Use .csv or .json")
                sys.exit(1)

            results = cli.web_search(queries, intent=args.search_intent)
            output_file = cli.save_results(results, "web_search_results")

            print(f"\n✓ Searched {results['succeeded']}/{results['total']} queries")
            print(f"  Intent: {args.search_intent}")
            print(f"  Results: {output_file}\n")

        # Single company enrichment
        elif args.company:
            results = cli.enrich_single_company(
                name=args.company,
                website=args.website,
                domain=args.domain,
            )

            if results['success']:
                print(f"\n✓ Company enriched successfully")
                print(f"  Name: {results['data'].get('name')}")
                print(f"  Industry: {results['data'].get('industry')}")
                print(f"  Size: {results['data'].get('company_size')}")
                print(f"  Revenue: {results['data'].get('revenue_estimate')}\n")
            else:
                print(f"\n✗ Error: {results['error']}\n")

        # Single individual enrichment
        elif args.individual:
            results = cli.enrich_single_individual(
                name=args.individual,
                email=args.email,
                linkedin_url=args.linkedin,
            )

            if results['success']:
                print(f"\n✓ Individual enriched successfully")
                print(f"  Name: {results['data'].get('name')}")
                print(f"  Title: {results['data'].get('title')}")
                print(f"  Company: {results['data'].get('company')}")
                print(f"  Email: {results['data'].get('email')}\n")
            else:
                print(f"\n✗ Error: {results['error']}\n")

    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)
    finally:
        cli.close()


if __name__ == "__main__":
    main()
