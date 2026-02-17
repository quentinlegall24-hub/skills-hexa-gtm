"""
Linkup MCP Server for real-time business data and contact verification.
Implements Model Context Protocol for Claude integration.
"""

import os
import logging
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
import requests
from mcp.server.models import InitializationOptions
from mcp.types import Tool, TextContent, ToolResult
import mcp

logger = logging.getLogger(__name__)


class ContactValidationResult(BaseModel):
    """Contact validation result model."""
    email: Optional[str] = None
    is_valid: bool
    deliverable: bool
    confidence_score: float
    validation_type: str  # 'email', 'phone', 'general'


class EmployeeDirectoryResult(BaseModel):
    """Employee directory lookup result."""
    company_name: str
    domain: Optional[str] = None
    employee_count: Optional[int] = None
    employees: List[Dict[str, Any]]
    departments: Optional[List[str]] = None


class WebSearchResult(BaseModel):
    """Web search result with custom intent."""
    query: str
    intent: str
    results: List[Dict[str, Any]]
    total_results: int
    search_metadata: Dict[str, Any]


class LinkupMCPServer:
    """MCP Server for Linkup contact verification and business data."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 30,
    ):
        """
        Initialize Linkup MCP Server.

        Args:
            api_key: Linkup API key (defaults to LINKUP_API_KEY env var)
            base_url: Base URL for Linkup API (defaults to LINKUP_API_BASE_URL env var)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or os.getenv("LINKUP_API_KEY")
        self.base_url = (base_url or os.getenv("LINKUP_API_BASE_URL",
                         "https://api.linkup.com")).rstrip("/")
        self.timeout = timeout

        if not self.api_key:
            raise ValueError("LINKUP_API_KEY environment variable is required")

        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        })

    def validate_email(self, email: str) -> ContactValidationResult:
        """
        Validate email address.

        Args:
            email: Email address to validate

        Returns:
            ContactValidationResult with validation status
        """
        endpoint = f"{self.base_url}/v1/contacts/validate-email"
        try:
            response = self.session.post(
                endpoint,
                json={"email": email},
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return ContactValidationResult(**data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error validating email: {e}")
            raise

    def validate_phone(self, phone: str, country_code: Optional[str] = None) -> ContactValidationResult:
        """
        Validate phone number.

        Args:
            phone: Phone number to validate
            country_code: Optional country code (e.g., 'US', 'FR')

        Returns:
            ContactValidationResult with validation status
        """
        endpoint = f"{self.base_url}/v1/contacts/validate-phone"
        payload = {"phone": phone}
        if country_code:
            payload["country_code"] = country_code

        try:
            response = self.session.post(
                endpoint,
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return ContactValidationResult(**data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error validating phone: {e}")
            raise

    def verify_contacts(self, contacts: List[Dict[str, str]]) -> List[ContactValidationResult]:
        """
        Verify multiple contacts in batch.

        Args:
            contacts: List of contact dictionaries with email/phone fields

        Returns:
            List of ContactValidationResult objects
        """
        endpoint = f"{self.base_url}/v1/contacts/batch-verify"
        try:
            response = self.session.post(
                endpoint,
                json={"contacts": contacts},
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return [ContactValidationResult(**item) for item in data.get("results", [])]
        except requests.exceptions.RequestException as e:
            logger.error(f"Error batch verifying contacts: {e}")
            raise

    def get_employee_directory(self, company_domain: str) -> EmployeeDirectoryResult:
        """
        Get employee directory for a company.

        Args:
            company_domain: Company domain (e.g., 'google.com')

        Returns:
            EmployeeDirectoryResult with employee information
        """
        endpoint = f"{self.base_url}/v1/companies/employee-directory"
        try:
            response = self.session.get(
                endpoint,
                params={"domain": company_domain},
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return EmployeeDirectoryResult(**data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching employee directory: {e}")
            raise

    def search_employees(
        self,
        company_domain: str,
        department: Optional[str] = None,
        title_query: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for employees within a company.

        Args:
            company_domain: Company domain
            department: Optional department to filter by
            title_query: Optional job title to search for

        Returns:
            List of employee records matching criteria
        """
        endpoint = f"{self.base_url}/v1/companies/search-employees"
        params = {"domain": company_domain}
        if department:
            params["department"] = department
        if title_query:
            params["title_query"] = title_query

        try:
            response = self.session.get(
                endpoint,
                params=params,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("employees", [])
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching employees: {e}")
            raise

    def detect_organization_changes(
        self,
        company_domain: str,
        since_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Detect organization changes (hiring, departures, etc.).

        Args:
            company_domain: Company domain
            since_date: Optional ISO date to get changes since

        Returns:
            Dictionary with organization change data
        """
        endpoint = f"{self.base_url}/v1/companies/changes"
        params = {"domain": company_domain}
        if since_date:
            params["since_date"] = since_date

        try:
            response = self.session.get(
                endpoint,
                params=params,
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error detecting organization changes: {e}")
            raise

    def web_search(
        self,
        query: str,
        intent: str,
        company_domain: Optional[str] = None,
        max_results: int = 10,
    ) -> WebSearchResult:
        """
        Perform a web search with custom intent.

        Args:
            query: Search query
            intent: Custom intent (e.g., "Last job posted on internet")
            company_domain: Optional company domain to limit search scope
            max_results: Maximum number of results to return

        Returns:
            WebSearchResult with search findings
        """
        endpoint = f"{self.base_url}/v1/search/web"
        payload = {
            "query": query,
            "intent": intent,
            "max_results": max_results,
        }
        if company_domain:
            payload["domain"] = company_domain

        try:
            response = self.session.post(
                endpoint,
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return WebSearchResult(**data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error performing web search: {e}")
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


# MCP Tool definitions
TOOLS = [
    {
        "name": "validate_email",
        "description": "Validate and verify an email address with real-time verification",
        "inputSchema": {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "Email address to validate",
                }
            },
            "required": ["email"],
        },
    },
    {
        "name": "validate_phone",
        "description": "Validate a phone number with optional country code",
        "inputSchema": {
            "type": "object",
            "properties": {
                "phone": {
                    "type": "string",
                    "description": "Phone number to validate",
                },
                "country_code": {
                    "type": "string",
                    "description": "Optional country code (e.g., 'US', 'FR')",
                },
            },
            "required": ["phone"],
        },
    },
    {
        "name": "verify_contacts_batch",
        "description": "Verify multiple contacts in a batch operation",
        "inputSchema": {
            "type": "object",
            "properties": {
                "contacts": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "email": {"type": "string"},
                            "phone": {"type": "string"},
                        },
                    },
                    "description": "List of contacts to verify",
                }
            },
            "required": ["contacts"],
        },
    },
    {
        "name": "get_employee_directory",
        "description": "Get employee directory for a company",
        "inputSchema": {
            "type": "object",
            "properties": {
                "company_domain": {
                    "type": "string",
                    "description": "Company domain (e.g., 'google.com')",
                }
            },
            "required": ["company_domain"],
        },
    },
    {
        "name": "search_employees",
        "description": "Search for employees within a company",
        "inputSchema": {
            "type": "object",
            "properties": {
                "company_domain": {
                    "type": "string",
                    "description": "Company domain",
                },
                "department": {
                    "type": "string",
                    "description": "Optional department filter",
                },
                "title_query": {
                    "type": "string",
                    "description": "Optional job title search query",
                },
            },
            "required": ["company_domain"],
        },
    },
    {
        "name": "detect_organization_changes",
        "description": "Detect recent organization changes (hiring, departures, etc.)",
        "inputSchema": {
            "type": "object",
            "properties": {
                "company_domain": {
                    "type": "string",
                    "description": "Company domain",
                },
                "since_date": {
                    "type": "string",
                    "description": "Optional ISO date to get changes since",
                },
            },
            "required": ["company_domain"],
        },
    },
    {
        "name": "web_search",
        "description": "Perform a web search with custom intent",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query",
                },
                "intent": {
                    "type": "string",
                    "description": "Custom intent (e.g., 'Last job posted on internet')",
                },
                "company_domain": {
                    "type": "string",
                    "description": "Optional company domain to limit search scope",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results (default: 10)",
                },
            },
            "required": ["query", "intent"],
        },
    },
]
