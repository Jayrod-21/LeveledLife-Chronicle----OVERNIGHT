# LeveledLife Chronicle — Class Service Unit Tests (P2-11)
# Version: v0.3.0
#
# Tests for class assignment and subclass unlock logic.

import pytest

from app.services.class_service import calculate_class, calculate_subclass


class TestClassAssignment:
    """Tests for the auto-class assignment algorithm."""

    def test_no_skills_returns_none(self):
        """With no skills, no class should be assigned."""
        assert calculate_class({}) is None

    def test_zero_xp_returns_none(self):
        """Skills with 0 XP should not assign a class."""
        assert calculate_class({"Technical": 0, "Fitness": 0}) is None

    def test_technical_dominant_is_architect(self):
        """Technical + Creative dominance should yield Architect."""
        result = calculate_class({
            "Technical": 5000,
            "Creative": 3000,
            "Fitness": 1000,
            "Business": 500,
        })
        assert result == "Architect"

    def test_business_dominant_is_sovereign(self):
        """Business/Strategy dominance should yield Sovereign."""
        result = calculate_class({
            "Business": 6000,
            "Strategy": 3000,
            "Technical": 1000,
        })
        assert result == "Sovereign"

    def test_fitness_dominant_is_vanguard(self):
        """Fitness dominance should yield Vanguard."""
        result = calculate_class({
            "Fitness": 8000,
            "Technical": 1000,
            "Learning": 500,
        })
        assert result == "Vanguard"

    def test_finance_dominant_is_phantom(self):
        """Finance dominance should yield Phantom."""
        result = calculate_class({
            "Finance": 7000,
            "Business": 1000,
        })
        assert result == "Phantom"

    def test_learning_dominant_is_scholar(self):
        """Learning/Research dominance should yield Scholar."""
        result = calculate_class({
            "Learning": 5000,
            "Research": 4000,
            "Technical": 1000,
        })
        assert result == "Scholar"

    def test_class_changes_with_xp_distribution(self):
        """Class should change when a different domain becomes dominant."""
        # Start with Technical dominant
        result1 = calculate_class({"Technical": 5000, "Fitness": 1000})
        assert result1 == "Architect"

        # Now Fitness becomes dominant
        result2 = calculate_class({"Technical": 5000, "Fitness": 10000})
        assert result2 == "Vanguard"


class TestSubclassUnlock:
    """Tests for subclass unlock detection."""

    def test_no_skills_no_subclass(self):
        """Empty skill trees should not unlock a subclass."""
        assert calculate_subclass({}, "Technical") is None

    def test_below_threshold(self):
        """Skills below 40% threshold should not unlock a subclass."""
        result = calculate_subclass(
            {"Python": 300, "JavaScript": 400, "Rust": 300},
            "Technical",
        )
        assert result is None

    def test_above_threshold(self):
        """A skill exceeding 40% of domain XP should unlock a subclass."""
        result = calculate_subclass(
            {"Python": 5000, "JavaScript": 1000, "Rust": 500},
            "Technical",
        )
        assert result == "Python Specialist"

    def test_exactly_40_no_unlock(self):
        """Exactly 40% should NOT unlock (must exceed, not equal)."""
        result = calculate_subclass(
            {"Python": 400, "JavaScript": 600},
            "Technical",
        )
        assert result is None

    def test_just_above_40_unlocks(self):
        """Just above 40% should unlock."""
        result = calculate_subclass(
            {"Python": 410, "JavaScript": 590},
            "Technical",
        )
        assert result == "Python Specialist"
