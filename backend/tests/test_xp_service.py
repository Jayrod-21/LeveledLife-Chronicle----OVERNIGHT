# LeveledLife Chronicle — XP Service Unit Tests (P2-11)
# Version: v0.3.0
#
# Tests for XP formula calculations. These verify the math behind
# the leveling system works correctly at various level ranges.

import pytest

from app.services.xp_service import (
    calculate_global_xp_threshold,
    calculate_skill_xp_threshold,
    calculate_level_from_xp,
    calculate_xp_progress,
)


class TestGlobalXPThreshold:
    """Tests for the global XP threshold formula: 100 * (level ^ 1.8)"""

    def test_level_1_requires_no_xp(self):
        """Level 1 is the starting level — requires 0 XP."""
        assert calculate_global_xp_threshold(1) == 0

    def test_level_0_returns_zero(self):
        """Edge case: level 0 or below should return 0."""
        assert calculate_global_xp_threshold(0) == 0
        assert calculate_global_xp_threshold(-1) == 0

    def test_level_2_threshold(self):
        """Level 2 should require 100 * (2 ^ 1.8) = ~349 XP."""
        result = calculate_global_xp_threshold(2)
        assert result == 348  # int(100 * 2^1.8) = int(348.22) = 348

    def test_level_10_threshold(self):
        """Level 10 should require a significant amount of XP."""
        result = calculate_global_xp_threshold(10)
        assert result > 5000  # Should be around 6310
        assert result < 7000

    def test_xp_increases_with_level(self):
        """Higher levels should always require more XP than lower levels."""
        for level in range(2, 50):
            assert calculate_global_xp_threshold(level + 1) > calculate_global_xp_threshold(level)

    def test_high_level_threshold(self):
        """Level 100 should require a very large amount of XP."""
        result = calculate_global_xp_threshold(100)
        assert result > 300000  # Should be around 398107


class TestSkillXPThreshold:
    """Tests for the skill XP threshold formula: 50 * (level ^ 2.0)"""

    def test_level_1_requires_no_xp(self):
        """Skill level 1 is the starting level — requires 0 XP."""
        assert calculate_skill_xp_threshold(1) == 0

    def test_level_2_threshold(self):
        """Skill level 2 should require 50 * (2 ^ 2) = 200 XP."""
        assert calculate_skill_xp_threshold(2) == 200

    def test_level_10_threshold(self):
        """Skill level 10 should require 50 * (10 ^ 2) = 5000 XP."""
        assert calculate_skill_xp_threshold(10) == 5000

    def test_skill_xp_steeper_than_global(self):
        """
        Skill XP should be steeper than global XP at higher levels.
        This ensures individual skills are harder to max out.
        """
        # At level 20, skill XP should require relatively more than global XP
        skill_threshold = calculate_skill_xp_threshold(20)
        global_threshold = calculate_global_xp_threshold(20)
        # Skill: 50 * 400 = 20000, Global: 100 * 20^1.8 ≈ 22000
        # At higher levels the skill curve catches up and surpasses
        skill_50 = calculate_skill_xp_threshold(50)
        global_50 = calculate_global_xp_threshold(50)
        assert skill_50 > global_50  # 125000 > ~115478

    def test_xp_increases_with_level(self):
        """Higher skill levels should always require more XP."""
        for level in range(2, 50):
            assert calculate_skill_xp_threshold(level + 1) > calculate_skill_xp_threshold(level)


class TestLevelFromXP:
    """Tests for reverse XP-to-level calculation."""

    def test_zero_xp_is_level_1(self):
        """A user with 0 XP should be level 1."""
        assert calculate_level_from_xp(0) == 1

    def test_exact_threshold(self):
        """XP exactly at a level threshold should grant that level."""
        # Global level 2 requires 348 XP
        threshold = calculate_global_xp_threshold(2)
        assert calculate_level_from_xp(threshold) == 2

    def test_between_levels(self):
        """XP between two thresholds should return the lower level."""
        threshold_2 = calculate_global_xp_threshold(2)
        threshold_3 = calculate_global_xp_threshold(3)
        mid_xp = (threshold_2 + threshold_3) // 2
        assert calculate_level_from_xp(mid_xp) == 2

    def test_skill_level_from_xp(self):
        """Skill XP calculation should use the skill curve."""
        # 200 XP is exactly skill level 2
        assert calculate_level_from_xp(200, is_skill=True) == 2
        # 199 XP is still skill level 1
        assert calculate_level_from_xp(199, is_skill=True) == 1

    def test_high_xp_returns_high_level(self):
        """Very high XP should return a high level without errors."""
        level = calculate_level_from_xp(1000000)
        assert level > 50


class TestXPProgress:
    """Tests for XP progress bar calculations."""

    def test_zero_xp_progress(self):
        """Level 1 with 0 XP should show 0% progress."""
        progress = calculate_xp_progress(0, 1)
        assert progress["progress_percent"] == 0.0
        assert progress["current_level"] == 1
        assert progress["xp_in_level"] == 0

    def test_midway_progress(self):
        """XP at 50% between levels should show ~50% progress."""
        threshold_1 = calculate_global_xp_threshold(1)  # 0
        threshold_2 = calculate_global_xp_threshold(2)  # 348
        mid_xp = threshold_2 // 2  # ~174
        progress = calculate_xp_progress(mid_xp, 1)
        assert 45.0 <= progress["progress_percent"] <= 55.0

    def test_progress_includes_all_fields(self):
        """Progress dict should contain all expected fields."""
        progress = calculate_xp_progress(100, 1)
        expected_keys = [
            "current_xp", "current_level", "xp_for_current_level",
            "xp_for_next_level", "xp_in_level", "xp_needed_for_next",
            "progress_percent",
        ]
        for key in expected_keys:
            assert key in progress, f"Missing key: {key}"
