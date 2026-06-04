"""
Unit tests for vaccine_schedule module.

Tests vaccine scheduling functionality including:
- Getting the full vaccine schedule
- Getting recommended vaccines based on birth date
- Generating vaccine reminders
- Vaccine info completeness
- Overdue detection
"""
import pytest
from datetime import date, timedelta
from vaccine_schedule import (
    get_vaccine_schedule, get_recommended_vaccines,
    generate_vaccine_reminders, VACCINE_SCHEDULE, VACCINE_INFO
)


class TestGetVaccineSchedule:
    """Test cases for get_vaccine_schedule."""

    def test_get_vaccine_schedule_returns_list(self):
        """Test that schedule is returned as a list."""
        schedule = get_vaccine_schedule()
        assert isinstance(schedule, list)

    def test_get_vaccine_schedule_length(self):
        """Test that schedule has correct number of entries."""
        schedule = get_vaccine_schedule()
        assert len(schedule) == len(VACCINE_SCHEDULE)

    def test_get_vaccine_schedule_has_required_fields(self):
        """Test that each entry has all required fields."""
        schedule = get_vaccine_schedule()
        for entry in schedule:
            assert "vaccine_name" in entry
            assert "vaccine_type" in entry
            assert "month_age" in entry
            assert "dose" in entry
            assert "total_doses" in entry
            assert "description" in entry

    def test_get_vaccine_schedule_month_ages(self):
        """Test that month ages are non-negative."""
        schedule = get_vaccine_schedule()
        for entry in schedule:
            assert entry["month_age"] >= 0

    def test_get_vaccine_schedule_sorted_by_age(self):
        """Test that schedule is sorted by month age."""
        schedule = get_vaccine_schedule()
        ages = [entry["month_age"] for entry in schedule]
        assert ages == sorted(ages)


class TestGetRecommendedVaccines:
    """Test cases for get_recommended_vaccines."""

    def test_get_recommended_basic(self):
        """Test basic recommendation with a birth date."""
        birth_date = (date.today() - timedelta(days=180)).strftime("%Y-%m-%d")
        result = get_recommended_vaccines(birth_date)
        assert "birth_date" in result
        assert "current_age_months" in result
        assert "overdue" in result
        assert "upcoming" in result
        assert "completed" in result
        assert "future" in result
        assert "summary" in result

    def test_get_recommended_newborn(self):
        """Test recommendation for a newborn (0 months)."""
        birth_date = date.today().strftime("%Y-%m-%d")
        result = get_recommended_vaccines(birth_date)
        assert result["current_age_months"] == 0
        # Newborn should have upcoming vaccines (at birth)
        assert len(result["upcoming"]) > 0 or len(result["overdue"]) > 0

    def test_get_recommended_with_completed(self):
        """Test recommendation with some completed vaccines."""
        birth_date = (date.today() - timedelta(days=180)).strftime("%Y-%m-%d")
        completed = [
            {"vaccine_type": "hepatitis_b", "dose": 1},
            {"vaccine_type": "bcg", "dose": 1},
            {"vaccine_type": "hepatitis_b", "dose": 2},
        ]
        result = get_recommended_vaccines(birth_date, completed_vaccines=completed)
        assert len(result["completed"]) == 3

    def test_get_recommended_summary(self):
        """Test that summary contains expected fields."""
        birth_date = (date.today() - timedelta(days=365)).strftime("%Y-%m-%d")
        result = get_recommended_vaccines(birth_date)
        summary = result["summary"]
        assert "total" in summary
        assert "completed_count" in summary
        assert "overdue_count" in summary
        assert "upcoming_count" in summary
        assert "completion_rate" in summary
        assert summary["total"] == len(VACCINE_SCHEDULE)

    def test_get_recommended_completion_rate(self):
        """Test completion rate calculation."""
        birth_date = (date.today() - timedelta(days=180)).strftime("%Y-%m-%d")
        # Complete all vaccines
        completed = []
        for name, month_age, dose, vtype in VACCINE_SCHEDULE:
            completed.append({"vaccine_type": vtype, "dose": dose})
        result = get_recommended_vaccines(birth_date, completed_vaccines=completed)
        assert result["summary"]["completion_rate"] == "100.0%"

    def test_get_recommended_invalid_date(self):
        """Test that invalid date format raises ValueError."""
        with pytest.raises(ValueError):
            get_recommended_vaccines("invalid-date")


class TestGenerateVaccineReminders:
    """Test cases for generate_vaccine_reminders."""

    def test_generate_reminders_basic(self):
        """Test basic reminder generation."""
        birth_date = (date.today() - timedelta(days=90)).strftime("%Y-%m-%d")
        reminders = generate_vaccine_reminders(birth_date)
        assert isinstance(reminders, list)

    def test_generate_reminders_have_required_fields(self):
        """Test that each reminder has required fields."""
        birth_date = (date.today() - timedelta(days=90)).strftime("%Y-%m-%d")
        reminders = generate_vaccine_reminders(birth_date)
        for reminder in reminders:
            assert "title" in reminder
            assert "reminder_type" in reminder
            assert "reminder_date" in reminder
            assert "reminder_time" in reminder
            assert "status" in reminder
            assert "notes" in reminder

    def test_generate_reminders_type_is_vaccine(self):
        """Test that all reminders are of vaccine type."""
        birth_date = (date.today() - timedelta(days=90)).strftime("%Y-%m-%d")
        reminders = generate_vaccine_reminders(birth_date)
        for reminder in reminders:
            assert reminder["reminder_type"] == "vaccine"

    def test_generate_reminders_status_is_pending(self):
        """Test that all reminders have pending status."""
        birth_date = (date.today() - timedelta(days=90)).strftime("%Y-%m-%d")
        reminders = generate_vaccine_reminders(birth_date)
        for reminder in reminders:
            assert reminder["status"] == "pending"

    def test_generate_reminders_with_completed(self):
        """Test that completed vaccines don't generate reminders."""
        birth_date = (date.today() - timedelta(days=90)).strftime("%Y-%m-%d")
        # Complete all vaccines
        completed = []
        for name, month_age, dose, vtype in VACCINE_SCHEDULE:
            completed.append({"vaccine_type": vtype, "dose": dose})
        reminders = generate_vaccine_reminders(birth_date, completed_vaccines=completed)
        assert len(reminders) == 0


class TestVaccineInfoCompleteness:
    """Test cases for vaccine information completeness."""

    def test_all_vaccine_types_have_info(self):
        """Test that all vaccine types in schedule have corresponding info."""
        vaccine_types_in_schedule = {v[3] for v in VACCINE_SCHEDULE}
        for vtype in vaccine_types_in_schedule:
            assert vtype in VACCINE_INFO, f"Missing info for vaccine type: {vtype}"

    def test_vaccine_info_has_required_fields(self):
        """Test that each vaccine info entry has required fields."""
        for vtype, info in VACCINE_INFO.items():
            assert "name" in info
            assert "doses" in info
            assert "description" in info

    def test_vaccine_info_doses_positive(self):
        """Test that all vaccine doses are positive."""
        for vtype, info in VACCINE_INFO.items():
            assert info["doses"] >= 1

    def test_vaccine_info_non_empty_description(self):
        """Test that all vaccine descriptions are non-empty."""
        for vtype, info in VACCINE_INFO.items():
            assert len(info["description"]) > 0

    def test_vaccine_schedule_dose_within_total(self):
        """Test that each dose number does not exceed total doses."""
        for name, month_age, dose, vtype in VACCINE_SCHEDULE:
            info = VACCINE_INFO[vtype]
            assert dose <= info["doses"], \
                f"{name} dose {dose} exceeds total {info['doses']}"


class TestOverdueDetection:
    """Test cases for overdue vaccine detection."""

    def test_overdue_detection_old_birth_date(self):
        """Test that old birth date produces overdue vaccines."""
        # Baby born 1 year ago should have overdue vaccines
        birth_date = (date.today() - timedelta(days=365)).strftime("%Y-%m-%d")
        result = get_recommended_vaccines(birth_date)
        # With no completed vaccines, many should be overdue
        assert len(result["overdue"]) > 0

    def test_overdue_detection_newborn(self):
        """Test that newborn has no overdue vaccines."""
        birth_date = date.today().strftime("%Y-%m-%d")
        result = get_recommended_vaccines(birth_date)
        # Newborn should not have overdue vaccines
        assert len(result["overdue"]) == 0

    def test_overdue_sorted_by_date(self):
        """Test that overdue vaccines are sorted by recommended date."""
        birth_date = (date.today() - timedelta(days=365)).strftime("%Y-%m-%d")
        result = get_recommended_vaccines(birth_date)
        dates = [entry["recommended_date"] for entry in result["overdue"]]
        assert dates == sorted(dates)

    def test_overdue_with_partial_completion(self):
        """Test overdue detection with partially completed vaccines."""
        birth_date = (date.today() - timedelta(days=365)).strftime("%Y-%m-%d")
        # Complete only birth vaccines
        completed = [
            {"vaccine_type": "hepatitis_b", "dose": 1},
            {"vaccine_type": "bcg", "dose": 1},
        ]
        result = get_recommended_vaccines(birth_date, completed_vaccines=completed)
        assert len(result["completed"]) == 2
        assert len(result["overdue"]) > 0

    def test_overdue_future_vaccines(self):
        """Test that far future vaccines are in future list."""
        birth_date = date.today().strftime("%Y-%m-%d")
        result = get_recommended_vaccines(birth_date)
        # 6-year vaccines should be in future
        future_types = {e["vaccine_type"] for e in result["future"]}
        assert "dt" in future_types or len(result["future"]) > 0
