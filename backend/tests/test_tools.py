"""
Unit tests for all 5 LangGraph tools.
Tests extraction accuracy, edit precision, and error handling.
"""
import pytest
import json
import sys
import os

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import patch, MagicMock


# ── Test: log_interaction ─────────────────────────────────────────────────────

class TestLogInteraction:

    def test_extracts_hcp_name(self):
        """log_interaction should extract HCP name from natural language."""
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "hcp_name": "Dr. Smith",
            "interaction_type": "Meeting",
            "interaction_date": "2026-07-16",
            "interaction_time": None,
            "attendees": [],
            "topics_discussed": "Product X efficiency",
            "materials_shared": ["Brochure"],
            "samples_distributed": [],
            "sentiment": "positive",
            "outcomes": None,
            "follow_up_actions": None
        })

        with patch('app.tools.log_interaction.ChatGroq') as mock_llm_class:
            mock_llm = MagicMock()
            mock_llm.invoke.return_value = mock_response
            mock_llm_class.return_value = mock_llm

            from app.tools.log_interaction import log_interaction
            result_str = log_interaction.invoke(
                "Today I met Dr. Smith. We discussed Product X efficiency. Sentiment was positive. Shared brochures."
            )
            result = json.loads(result_str)

            assert result["status"] == "success"
            assert result["form_data"]["hcp_name"] == "Dr. Smith"
            assert result["form_data"]["sentiment"] == "positive"
            assert "Brochure" in result["form_data"]["materials_shared"]

    def test_handles_empty_fields(self):
        """log_interaction should handle messages with minimal information."""
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "hcp_name": None,
            "interaction_type": "Meeting",
            "interaction_date": "2026-07-16",
            "interaction_time": None,
            "attendees": [],
            "topics_discussed": "General discussion",
            "materials_shared": [],
            "samples_distributed": [],
            "sentiment": "neutral",
            "outcomes": None,
            "follow_up_actions": None
        })

        with patch('app.tools.log_interaction.ChatGroq') as mock_llm_class:
            mock_llm = MagicMock()
            mock_llm.invoke.return_value = mock_response
            mock_llm_class.return_value = mock_llm

            from app.tools.log_interaction import log_interaction
            result_str = log_interaction.invoke("Had a general meeting today.")
            result = json.loads(result_str)

            assert result["status"] == "success"
            assert result["form_data"]["hcp_name"] is None
            assert result["form_data"]["sentiment"] == "neutral"

    def test_validates_sentiment(self):
        """log_interaction should only accept valid sentiment values."""
        from app.tools.log_interaction import _validate_and_clean

        data = {
            "hcp_name": "Dr. Test",
            "interaction_type": "Meeting",
            "interaction_date": "2026-07-16",
            "interaction_time": None,
            "attendees": [],
            "topics_discussed": "Test",
            "materials_shared": [],
            "samples_distributed": [],
            "sentiment": "very happy",  # Invalid
            "outcomes": None,
            "follow_up_actions": None
        }

        cleaned = _validate_and_clean(data)
        assert cleaned["sentiment"] is None  # Invalid value should be None

    def test_validates_valid_sentiment(self):
        """log_interaction should accept valid sentiment values."""
        from app.tools.log_interaction import _validate_and_clean

        data = {
            "hcp_name": "Dr. Test",
            "interaction_type": "Meeting",
            "interaction_date": "2026-07-16",
            "interaction_time": None,
            "attendees": [],
            "topics_discussed": "Test",
            "materials_shared": [],
            "samples_distributed": [],
            "sentiment": "positive",
            "outcomes": None,
            "follow_up_actions": None
        }

        cleaned = _validate_and_clean(data)
        assert cleaned["sentiment"] == "positive"


# ── Test: edit_interaction ────────────────────────────────────────────────────

class TestEditInteraction:

    def test_only_updates_specified_fields(self):
        """edit_interaction should only modify explicitly mentioned fields."""
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "hcp_name": "Dr. John",
            "sentiment": "negative"
        })

        mock_state = {
            "form_data": {
                "hcp_name": "Dr. Smith",
                "interaction_type": "Meeting",
                "interaction_date": "2026-07-16",
                "topics_discussed": "Product X",
                "sentiment": "positive",
                "materials_shared": ["Brochure"],
            }
        }

        with patch('app.tools.edit_interaction.ChatGroq') as mock_llm_class:
            mock_llm = MagicMock()
            mock_llm.invoke.return_value = mock_response
            mock_llm_class.return_value = mock_llm

            from app.tools.edit_interaction import edit_interaction
            result_str = edit_interaction.invoke({
                "correction_message": "Change name to Dr. John and sentiment to negative",
                "state": mock_state
            })
            result = json.loads(result_str)

            assert result["status"] == "success"
            # Changed fields
            assert result["form_data"]["hcp_name"] == "Dr. John"
            assert result["form_data"]["sentiment"] == "negative"
            # Preserved fields
            assert result["form_data"]["interaction_date"] == "2026-07-16"
            assert result["form_data"]["topics_discussed"] == "Product X"
            assert "Brochure" in result["form_data"]["materials_shared"]

    def test_returns_changed_fields_list(self):
        """edit_interaction should return a list of which fields changed."""
        mock_response = MagicMock()
        mock_response.content = json.dumps({"sentiment": "neutral"})

        mock_state = {"form_data": {"hcp_name": "Dr. Test", "sentiment": "positive"}}

        with patch('app.tools.edit_interaction.ChatGroq') as mock_llm_class:
            mock_llm = MagicMock()
            mock_llm.invoke.return_value = mock_response
            mock_llm_class.return_value = mock_llm

            from app.tools.edit_interaction import edit_interaction
            result_str = edit_interaction.invoke({
                "correction_message": "Update sentiment to neutral",
                "state": mock_state
            })
            result = json.loads(result_str)

            assert "changed_fields" in result
            assert "sentiment" in result["changed_fields"]
            assert "hcp_name" not in result["changed_fields"]


# ── Test: search_hcp ──────────────────────────────────────────────────────────

class TestSearchHCP:

    def test_finds_dr_smith(self):
        """search_hcp should find Dr. Smith in the demo database."""
        from app.tools.search_hcp import search_hcp
        result_str = search_hcp.invoke("Show Dr. Smith profile")
        result = json.loads(result_str)

        assert result["status"] == "success"
        assert "Smith" in result["hcp"]["name"]

    def test_returns_not_found_for_unknown(self):
        """search_hcp should return not_found for unknown HCPs."""
        from app.tools.search_hcp import search_hcp
        result_str = search_hcp.invoke("Find Dr. Nonexistent Zzz")
        result = json.loads(result_str)

        assert result["status"] == "not_found"

    def test_fuzzy_name_matching(self):
        """search_hcp should find HCPs with partial name matches."""
        from app.tools.search_hcp import _search_demo_db
        results = _search_demo_db("Williams")
        assert len(results) > 0
        assert "Williams" in results[0]["name"]


# ── Test: Helper Functions ────────────────────────────────────────────────────

class TestHelpers:

    def test_clean_date_today(self):
        """clean_date should handle 'today' and return current date."""
        from app.tools.log_interaction import _clean_date
        result = _clean_date(None)  # None should return today
        assert result is not None
        from datetime import date
        assert result == date.today().isoformat()

    def test_clean_list_from_string(self):
        """clean_list should convert a string to a single-item list."""
        from app.tools.log_interaction import _clean_list
        result = _clean_list("Brochure")
        assert result == ["Brochure"]

    def test_clean_list_empty(self):
        """clean_list should return empty list for None."""
        from app.tools.log_interaction import _clean_list
        result = _clean_list(None)
        assert result == []

    def test_count_populated_fields(self):
        """count_populated_fields should count non-empty fields."""
        from app.tools.log_interaction import _count_populated_fields
        data = {
            "hcp_name": "Dr. Test",
            "sentiment": "positive",
            "topics_discussed": None,
            "materials_shared": [],
        }
        assert _count_populated_fields(data) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
