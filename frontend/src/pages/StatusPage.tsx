// LeveledLife Chronicle — Status Page (Main Dashboard) (P4-04)
// Version: v0.5.0
//
// The primary dashboard — displays character level, class, XP bars,
// top skills, and recent achievements. Inspired by Solo Leveling's
// system popup HUD.

import React, { useEffect, useState } from "react";
import { CharacterStatus } from "../types";
import { getCharacterStatus } from "../services/api";
import XPBar from "../components/XPBar";
import "./StatusPage.css";

interface StatusPageProps {
  /** Called when the user wants to open the daily questionnaire */
  onOpenQuestionnaire: (type: "daily" | "weekly") => void;
}

/**
 * StatusPage — Main character dashboard.
 *
 * Shows the character's level, class, XP progress, top skills,
 * and recent achievements in a game HUD layout.
 */
const StatusPage: React.FC<StatusPageProps> = ({ onOpenQuestionnaire }) => {
  const [status, setStatus] = useState<CharacterStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch character status on mount
  useEffect(() => {
    loadStatus();
  }, []);

  const loadStatus = () => {
    setLoading(true);
    getCharacterStatus()
      .then(setStatus)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  if (loading) {
    return <div className="page-loading">Initializing system...</div>;
  }

  if (error) {
    return <div className="page-error">System Error: {error}</div>;
  }

  if (!status) return null;

  return (
    <div className="status-page">
      {/* Character Header */}
      <div className="char-header glow-box">
        <div className="char-level-badge">
          <span className="char-level-num">{status.global_level}</span>
          <span className="char-level-label">LEVEL</span>
        </div>
        <div className="char-info">
          <h1 className="char-name">{status.display_name}</h1>
          <div className="char-class">
            {status.character_class ? (
              <>
                <span className="class-name glow-text">{status.character_class}</span>
                {status.subclass && (
                  <span className="subclass-name"> — {status.subclass}</span>
                )}
              </>
            ) : (
              <span className="class-unassigned">Class: Unassigned</span>
            )}
          </div>
        </div>
      </div>

      {/* Global XP Bar */}
      <div className="section-card glow-box">
        <XPBar
          progress={status.global_progress}
          label="Global Experience"
          variant="blue"
        />
        <div className="total-xp">
          Total XP: {status.global_xp.toLocaleString()}
        </div>
      </div>

      {/* Top Skills */}
      <div className="section-card glow-box">
        <h2 className="section-title">Top Skills</h2>
        {status.top_skills.length > 0 ? (
          status.top_skills.map((skill) => (
            <div key={`${skill.domain}-${skill.name}`} className="skill-row">
              <div className="skill-info">
                <span className="skill-name">{skill.name}</span>
                <span className="skill-domain">{skill.domain}</span>
              </div>
              {skill.progress && (
                <XPBar
                  progress={skill.progress}
                  variant="green"
                  showNumbers={false}
                />
              )}
            </div>
          ))
        ) : (
          <p className="empty-state">No skills leveled yet. Log some XP to get started!</p>
        )}
      </div>

      {/* Recent Achievements */}
      <div className="section-card glow-box">
        <h2 className="section-title">
          Achievements
          <span className="achievement-count">{status.total_achievements}</span>
        </h2>
        {status.recent_achievements.length > 0 ? (
          status.recent_achievements.map((ach) => (
            <div key={ach.id} className="achievement-row">
              <span className="achievement-icon">★</span>
              <span className="achievement-title">{ach.title}</span>
              <span className="achievement-xp">+{ach.xp_awarded} XP</span>
            </div>
          ))
        ) : (
          <p className="empty-state">No achievements yet. Keep pushing!</p>
        )}
      </div>

      {/* Quest Buttons */}
      <div className="quest-buttons">
        <button
          className="quest-btn quest-daily"
          onClick={() => onOpenQuestionnaire("daily")}
        >
          <span className="quest-btn-icon">◇</span>
          Daily Check-In
        </button>
        <button
          className="quest-btn quest-weekly"
          onClick={() => onOpenQuestionnaire("weekly")}
        >
          <span className="quest-btn-icon">◆</span>
          Weekly Review
        </button>
      </div>
    </div>
  );
};

export default StatusPage;
