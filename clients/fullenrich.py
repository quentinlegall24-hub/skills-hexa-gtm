"""
Fullenrich API Client for enriching company and individual profiles.
"""

import os
import logging
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
import requests
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class CompanyProfile(BaseModel):
    """Company enrichment data model."""
    name: str
    industry: Optional[str] = None
    founding_date: Optional[str] = None
    company_size: Optional[str] = None
    revenue_estimate: Optional[str] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    technology_stack: Optional[List[str]] = None
    funding_rounds: Optional[List[Dict[str, Any]]] = None
    investors: Optional[List[str]] = None


class IndividualProfile(BaseModel):
    """Individual enrichment data model."""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    linkedin_profile: Optional[str] = None
    twitter_profile: Optional[str] = None
    github_profile: Optional[str] = None
    skills: Optional[List[str]] = None
    experience: Optional[List[Dict[str, Any]]] = None


class FullenrichClient:
    """Client for Fullenrich API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 30,
    ):
        """
        Initialize Fullenrich API client.

        Args:
            api_key: Fullenrich API key (defaults to FULLENRICH_API_KEY env var)
            base_url: Base URL for Fullenrich API (defaults to FULLENRICH_API_BASE_URL env var)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or os.getenv("FULLENRICH_API_KEY")
        self.base_url = (base_url or os.getenv("FULLENRICH_API_BASE_URL",
                         "https://api.fullenrich.com")).rstrip("/")
        self.timeout = timeout

        if not self.api_key:
            raise ValueError("FULLENRICH_API_KEY environment variable is required")

        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        })

    def enrich_company(self, **kwargs) -> CompanyProfile:
        """
        Enrich company profile with data.

        Args:
            name: Company name (required)
            website: Company website (optional, can improve accuracy)
            domain: Company domain (optional)

        Returns:
            CompanyProfile with enriched data
        """
        if not kwargs.get("name"):
            raise ValueError("Company name is required")

        endpoint = f"{self.base_url}/v1/companies/enrich"
        try:
            response = self.session.post(
                endpoint,
                json=kwargs,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return CompanyProfile(**data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error enriching company: {e}")
            raise

    def enrich_individual(self, **kwargs) -> IndividualProfile:
        """
        Enrich individual profile with data.

        Args:
            name: Person name (required)
            email: Email address (optional, can improve accuracy)
            company: Company name (optional)
            linkedin_url: LinkedIn profile URL (optional)

        Returns:
            IndividualProfile with enriched data
        """
        if not kwargs.get("name"):
            raise ValueError("Individual name is required")

        endpoint = f"{self.base_url}/v1/individuals/enrich"
        try:
            response = self.session.post(
                endpoint,
                json=kwargs,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return IndividualProfile(**data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error enriching individual: {e}")
            raise

    def bulk_enrich_companies(
        self,
        companies: List[Dict[str, str]],
        batch_size: int = 100,
    ) -> List[CompanyProfile]:
        """
        Enrich multiple companies in bulk.

        Args:
            companies: List of company dictionaries with at least 'name' field
            batch_size: Number of companies to process per batch

        Returns:
            List of enriched CompanyProfile objects
        """
        results = []
        for i in range(0, len(companies), batch_size):
            batch = companies[i : i + batch_size]
            endpoint = f"{self.base_url}/v1/companies/bulk-enrich"
            try:
                response = self.session.post(
                    endpoint,
                    json={"companies": batch},
                    timeout=self.timeout,
                )
                response.raise_for_status()
                data = response.json()
                results.extend([CompanyProfile(**item) for item in data.get("results", [])])
            except requests.exceptions.RequestException as e:
                logger.error(f"Error in bulk company enrichment batch {i//batch_size}: {e}")
                continue

        return results

    def bulk_enrich_individuals(
        self,
        individuals: List[Dict[str, str]],
        batch_size: int = 100,
    ) -> List[IndividualProfile]:
        """
        Enrich multiple individuals in bulk.

        Args:
            individuals: List of individual dictionaries with at least 'name' field
            batch_size: Number of individuals to process per batch

        Returns:
            List of enriched IndividualProfile objects
        """
        results = []
        for i in range(0, len(individuals), batch_size):
            batch = individuals[i : i + batch_size]
            endpoint = f"{self.base_url}/v1/individuals/bulk-enrich"
            try:
                response = self.session.post(
                    endpoint,
                    json={"individuals": batch},
                    timeout=self.timeout,
                )
                response.raise_for_status()
                data = response.json()
                results.extend([IndividualProfile(**item) for item in data.get("results", [])])
            except requests.exceptions.RequestException as e:
                logger.error(f"Error in bulk individual enrichment batch {i//batch_size}: {e}")
                continue

        return results

    def get_company_by_domain(self, domain: str) -> CompanyProfile:
        """
        Get company information by domain.

        Args:
            domain: Company domain (e.g., 'google.com')

        Returns:
            CompanyProfile with data for the domain
        """
        endpoint = f"{self.base_url}/v1/companies/by-domain"
        try:
            response = self.session.get(
                endpoint,
                params={"domain": domain},
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return CompanyProfile(**data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching company by domain: {e}")
            raise

    def close(self):
        """Close the session."""
        self.session.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
