import re
import time
from typing import Any

import httpx

from .config import settings


class SalesforceError(RuntimeError):
    """Raised when Salesforce returns an API or authentication error."""


class SalesforceClient:
    """Small REST client supporting mock mode and OAuth client-credentials auth."""

    def __init__(self) -> None:
        self._token: str | None = None
        self._token_expiry = 0.0
        self._mock_records: dict[str, dict[str, Any]] = {
            "a00MOCK00000001": {
                "Id": "a00MOCK00000001",
                "Name": "Northstar Agency Seat",
                settings.salesforce_agency_field: "Northstar Media",
                settings.salesforce_dsp_field: "The Trade Desk",
                settings.salesforce_status_field: "Active",
            },
            "a00MOCK00000002": {
                "Id": "a00MOCK00000002",
                "Name": "BluePeak Agency Seat",
                settings.salesforce_agency_field: "BluePeak",
                settings.salesforce_dsp_field: "DV360",
                settings.salesforce_status_field: "Pending",
            },
        }

    @staticmethod
    def _validate_identifier(value: str) -> str:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", value):
            raise ValueError("Invalid Salesforce object or field API name.")
        return value

    @staticmethod
    def _soql_escape(value: str) -> str:
        return value.replace("\\", "\\\\").replace("'", "\\'")

    async def _access_token(self) -> tuple[str, str]:
        now = time.time()
        if self._token and now < self._token_expiry - 60:
            return self._token, settings.salesforce_base_url.rstrip("/")

        required = [
            settings.salesforce_base_url,
            settings.salesforce_client_id,
            settings.salesforce_client_secret,
        ]
        if not all(required):
            raise SalesforceError("Salesforce OAuth settings are incomplete.")

        # Salesforce client-credentials flow requires the org's My Domain URL.
        token_url = settings.salesforce_base_url.rstrip("/") + "/services/oauth2/token"
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                token_url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": settings.salesforce_client_id,
                    "client_secret": settings.salesforce_client_secret,
                },
            )
        if response.is_error:
            raise SalesforceError(f"Salesforce OAuth failed ({response.status_code}).")
        payload = response.json()
        self._token = payload["access_token"]
        self._token_expiry = now + 3000
        return self._token, payload.get("instance_url", settings.salesforce_base_url).rstrip("/")

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        token, instance_url = await self._access_token()
        url = f"{instance_url}/services/data/{settings.salesforce_api_version}{path}"
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(method, url, headers=headers, **kwargs)
        if response.status_code == 401:
            self._token = None
            raise SalesforceError("Salesforce authorization expired; retry the request.")
        if response.is_error:
            # Avoid returning raw response bodies which may contain sensitive data.
            raise SalesforceError(f"Salesforce API request failed ({response.status_code}).")
        if response.status_code == 204 or not response.content:
            return {"success": True}
        return response.json()

    async def search_seats(self, agency_name: str, limit: int = 10) -> list[dict[str, Any]]:
        limit = max(1, min(limit, 50))
        if settings.salesforce_mock_mode:
            needle = agency_name.casefold()
            return [
                row.copy() for row in self._mock_records.values()
                if needle in str(row.get(settings.salesforce_agency_field, "")).casefold()
            ][:limit]

        obj = self._validate_identifier(settings.salesforce_seat_object)
        agency_field = self._validate_identifier(settings.salesforce_agency_field)
        soql = (
            f"SELECT Id, Name, {agency_field}, "
            f"{self._validate_identifier(settings.salesforce_dsp_field)}, "
            f"{self._validate_identifier(settings.salesforce_status_field)} "
            f"FROM {obj} WHERE {agency_field} LIKE '%{self._soql_escape(agency_name)}%' "
            f"ORDER BY LastModifiedDate DESC LIMIT {limit}"
        )
        result = await self._request("GET", "/query", params={"q": soql})
        return result.get("records", [])

    async def create_seat(self, agency_name: str, dsp: str, status: str) -> dict[str, Any]:
        if settings.salesforce_mock_mode:
            record_id = f"a00MOCK{len(self._mock_records) + 1:08d}"
            record = {
                "Id": record_id,
                "Name": f"{agency_name} - {dsp}",
                settings.salesforce_agency_field: agency_name,
                settings.salesforce_dsp_field: dsp,
                settings.salesforce_status_field: status,
            }
            self._mock_records[record_id] = record
            return {"id": record_id, "success": True, "mock": True}

        obj = self._validate_identifier(settings.salesforce_seat_object)
        payload = {
            "Name": f"{agency_name} - {dsp}",
            self._validate_identifier(settings.salesforce_agency_field): agency_name,
            self._validate_identifier(settings.salesforce_dsp_field): dsp,
            self._validate_identifier(settings.salesforce_status_field): status,
        }
        return await self._request("POST", f"/sobjects/{obj}", json=payload)

    async def update_seat_status(self, record_id: str, status: str) -> dict[str, Any]:
        if not re.fullmatch(r"[a-zA-Z0-9]{15,18}", record_id):
            raise ValueError("Invalid Salesforce record ID.")
        if settings.salesforce_mock_mode:
            record = self._mock_records.get(record_id)
            if not record:
                raise SalesforceError("Agency seat record not found.")
            record[settings.salesforce_status_field] = status
            return {"id": record_id, "success": True, "mock": True}

        obj = self._validate_identifier(settings.salesforce_seat_object)
        field = self._validate_identifier(settings.salesforce_status_field)
        return await self._request(
            "PATCH", f"/sobjects/{obj}/{record_id}", json={field: status}
        )


salesforce = SalesforceClient()
