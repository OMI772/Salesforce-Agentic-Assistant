from .config import settings
from .salesforce_client import salesforce


async def search_agency_seats(agency_name: str, limit: int = 10) -> dict:
    """Search Salesforce agency seat records by agency name. Read-only operation."""
    records = await salesforce.search_seats(agency_name, limit)
    return {"count": len(records), "records": records}


async def create_agency_seat(
    agency_name: str, dsp: str, status: str, confirmed: bool
) -> dict:
    """Create an agency seat. Requires confirmed=true and server-side writes enabled."""
    if not confirmed:
        return {"success": False, "message": "Creation requires explicit user confirmation."}
    if not settings.salesforce_allow_writes:
        return {"success": False, "message": "Writes are disabled by server configuration."}
    if not agency_name.strip() or not dsp.strip():
        return {"success": False, "message": "Agency name and DSP are required."}
    allowed_statuses = {"Active", "Pending", "Paused"}
    if status not in allowed_statuses:
        return {"success": False, "message": f"Status must be one of {sorted(allowed_statuses)}."}
    return await salesforce.create_seat(agency_name.strip(), dsp.strip(), status)


async def update_agency_seat_status(record_id: str, status: str, confirmed: bool) -> dict:
    """Update an agency seat status. Requires confirmed=true and server-side writes enabled."""
    if not confirmed:
        return {"success": False, "message": "Update requires explicit user confirmation."}
    if not settings.salesforce_allow_writes:
        return {"success": False, "message": "Writes are disabled by server configuration."}
    if status not in {"Active", "Pending", "Paused"}:
        return {"success": False, "message": "Unsupported status."}
    return await salesforce.update_seat_status(record_id, status)
