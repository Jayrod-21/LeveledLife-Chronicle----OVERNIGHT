// LeveledLife Chronicle — Achievements Page (P4-03)
// Version: v0.5.0
//
// Shows all achievements with tabs for pending/confirmed.

import React, { useEffect, useState } from "react";
import { Achievement } from "../types";
import { getAchievements, confirmAchievement } from "../services/api";
import "./AchievementsPage.css";

/**
 * AchievementsPage — View and confirm achievements.
 */
const AchievementsPage: React.FC = () => {
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [filter, setFilter] = useState<"all" | "pending" | "confirmed">("all");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAchievements();
  }, [filter]);

  const loadAchievements = () => {
    setLoading(true);
    const status = filter === "all" ? undefined : filter;
    getAchievements(status)
      .then(setAchievements)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  const handleConfirm = async (id: string) => {
    try {
      await confirmAchievement(id);
      loadAchievements();
    } catch (err) {
      console.error("Failed to confirm:", err);
    }
  };

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return "Pending";
    return new Date(dateStr).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    });
  };

  return (
    <div className="achievements-page">
      <h1 className="page-title glow-text">Achievements</h1>

      {/* Filter Tabs */}
      <div className="filter-tabs">
        {(["all", "pending", "confirmed"] as const).map((f) => (
          <button
            key={f}
            className={`filter-tab ${filter === f ? "filter-active" : ""}`}
            onClick={() => setFilter(f)}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      {/* Achievement List */}
      {loading ? (
        <div className="page-loading">Loading...</div>
      ) : achievements.length === 0 ? (
        <div className="empty-state">No achievements found.</div>
      ) : (
        <div className="achievement-list">
          {achievements.map((ach) => (
            <div key={ach.id} className="ach-card glow-box">
              <div className="ach-header">
                <span className="ach-icon">
                  {ach.confirmed_at ? "★" : "☆"}
                </span>
                <div className="ach-info">
                  <span className="ach-title">{ach.title}</span>
                  <span className="ach-meta">
                    {ach.source} · {formatDate(ach.confirmed_at || ach.created_at)}
                    {ach.skill_domain && ` · ${ach.skill_domain}`}
                  </span>
                </div>
                <span className="ach-xp">+{ach.xp_awarded} XP</span>
              </div>
              {ach.description && (
                <p className="ach-desc">{ach.description}</p>
              )}
              {/* Show confirm button for pending achievements */}
              {!ach.confirmed_at && (
                <button
                  className="btn-confirm"
                  onClick={() => handleConfirm(ach.id)}
                >
                  Confirm & Earn XP
                </button>
              )}
              {/* Show confidence for AI-detected */}
              {ach.confidence !== null && (
                <span className="ach-confidence">
                  AI Confidence: {Math.round(ach.confidence * 100)}%
                </span>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AchievementsPage;
