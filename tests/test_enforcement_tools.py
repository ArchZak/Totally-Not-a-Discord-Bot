from unittest.mock import AsyncMock

import pytest

from bot.internals.services.cases import SQLiteCases
from bot.tools import enforcement_tools as tools


@pytest.mark.asyncio
async def test_failed_dm_can_be_retried_without_another_ban(tmp_path, monkeypatch):
    path = tmp_path / "cases.db"
    monkeypatch.setattr(tools, "case_store", lambda: SQLiteCases(path))
    member = AsyncMock()
    monkeypatch.setattr(
        tools.enforcement, "fetch_member", AsyncMock(return_value=member)
    )
    send = AsyncMock(side_effect=[None, 123])
    monkeypatch.setattr(tools, "send_direct_message_service", send)
    case = await tools.ban_user(123, "Repeated spam")
    assert (case["action_status"], case["dm_status"]) == ("applied", "failed")
    for _ in range(2):
        result = await tools.retry_case_notification(case["case_id"])
        assert result["dm_status"] == "sent"
    member.ban.assert_awaited_once_with(reason="Repeated spam")
    assert send.await_count == 2
    assert (await tools.get_member_history(123))["cases"] == [result]
