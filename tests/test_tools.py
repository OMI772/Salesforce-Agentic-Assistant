import pytest

from salesforce_agent.config import settings
from salesforce_agent.tools import (
    create_agency_seat,
    search_agency_seats,
    update_agency_seat_status,
)


@pytest.mark.asyncio
async def test_search_mock_records():
    settings.salesforce_mock_mode = True
    result = await search_agency_seats("Northstar")
    assert result["count"] == 1
    assert result["records"][0]["Name"] == "Northstar Agency Seat"


@pytest.mark.asyncio
async def test_write_requires_confirmation():
    settings.salesforce_allow_writes = True
    result = await create_agency_seat("Test Agency", "DV360", "Pending", confirmed=False)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_write_disabled_by_default():
    settings.salesforce_allow_writes = False
    result = await create_agency_seat("Test Agency", "DV360", "Pending", confirmed=True)
    assert result["success"] is False
