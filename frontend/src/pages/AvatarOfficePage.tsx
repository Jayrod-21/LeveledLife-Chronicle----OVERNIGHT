// LeveledLife Chronicle — Avatar & Office Page (P5, P6)
// Version: v0.5.0
//
// Combined Avatar and Office environment page.
// Phase 5 adds SVG avatar system, Phase 6 adds office items.
// This is the scaffolded UI with placeholders for SVG content.

import React, { useEffect, useState } from "react";
import { CharacterStatus } from "../types";
import { getCharacterStatus } from "../services/api";
import "./AvatarOfficePage.css";

/**
 * AvatarOfficePage — Character avatar display and interactive office.
 */
const AvatarOfficePage: React.FC = () => {
  const [status, setStatus] = useState<CharacterStatus | null>(null);
  const [view, setView] = useState<"avatar" | "office">("avatar");

  useEffect(() => {
    getCharacterStatus().then(setStatus).catch(console.error);
  }, []);

  return (
    <div className="avatar-office-page">
      {/* View Toggle */}
      <div className="view-toggle">
        <button
          className={`toggle-btn ${view === "avatar" ? "toggle-active" : ""}`}
          onClick={() => setView("avatar")}
        >
          Avatar
        </button>
        <button
          className={`toggle-btn ${view === "office" ? "toggle-active" : ""}`}
          onClick={() => setView("office")}
        >
          Office
        </button>
      </div>

      {view === "avatar" ? (
        /* ---- Avatar View ---- */
        <div className="avatar-section">
          {/* Avatar SVG Display Area */}
          <div className="avatar-display glow-box">
            <div className="avatar-placeholder">
              {/* SVG avatar layers will be rendered here in Phase 5 */}
              <div className="avatar-silhouette">
                <div className="avatar-head" />
                <div className="avatar-body" />
              </div>
              <div className="avatar-class-badge glow-text">
                {status?.character_class || "Unclassed"}
              </div>
            </div>
          </div>

          {/* Stats Overlay */}
          {status && (
            <div className="avatar-stats glow-box">
              <div className="stat-row">
                <span className="stat-label">Level</span>
                <span className="stat-value glow-text">{status.global_level}</span>
              </div>
              <div className="stat-row">
                <span className="stat-label">Class</span>
                <span className="stat-value">{status.character_class || "—"}</span>
              </div>
              <div className="stat-row">
                <span className="stat-label">Subclass</span>
                <span className="stat-value">{status.subclass || "—"}</span>
              </div>
              <div className="stat-row">
                <span className="stat-label">Total XP</span>
                <span className="stat-value">{status.global_xp.toLocaleString()}</span>
              </div>
            </div>
          )}

          {/* Customization Controls (placeholder) */}
          <div className="customize-section glow-box">
            <h3 className="section-title">Customization</h3>
            <p className="placeholder-text">
              Avatar customization (skin tone, hair, outfit) coming in Phase 5
            </p>
          </div>
        </div>
      ) : (
        /* ---- Office View ---- */
        <div className="office-section">
          {/* Office SVG Display Area */}
          <div className="office-display glow-box">
            <div className="office-room">
              {/* Base room SVG will be rendered here in Phase 6 */}
              <div className="room-floor" />
              <div className="room-wall" />

              {/* Furniture items (placeholder positions) */}
              <div className="office-item item-desk" title="Desk — always present">
                <span className="item-icon">⊞</span>
                <span className="item-label">Desk</span>
              </div>
              <div className="office-item item-locked" title="Bookshelf — Learning Lv.5">
                <span className="item-icon">🔒</span>
                <span className="item-label">Bookshelf</span>
              </div>
              <div className="office-item item-locked" title="Whiteboard — Strategy Lv.3">
                <span className="item-icon">🔒</span>
                <span className="item-label">Whiteboard</span>
              </div>
              <div className="office-item item-locked" title="Gym Corner — Fitness Lv.5">
                <span className="item-icon">🔒</span>
                <span className="item-label">Gym</span>
              </div>
            </div>
          </div>

          {/* Unlock Progress */}
          <div className="unlock-list glow-box">
            <h3 className="section-title">Office Upgrades</h3>
            <div className="unlock-item">
              <span className="unlock-icon">⊞</span>
              <span className="unlock-name">Desk</span>
              <span className="unlock-status unlocked">Unlocked</span>
            </div>
            <div className="unlock-item">
              <span className="unlock-icon">📚</span>
              <span className="unlock-name">Bookshelf</span>
              <span className="unlock-status locked">Learning Lv.5</span>
            </div>
            <div className="unlock-item">
              <span className="unlock-icon">📋</span>
              <span className="unlock-name">Whiteboard</span>
              <span className="unlock-status locked">Strategy Lv.3</span>
            </div>
            <div className="unlock-item">
              <span className="unlock-icon">💪</span>
              <span className="unlock-name">Gym Corner</span>
              <span className="unlock-status locked">Fitness Lv.5</span>
            </div>
            <div className="unlock-item">
              <span className="unlock-icon">🖥</span>
              <span className="unlock-name">Workstation</span>
              <span className="unlock-status locked">Technical Lv.8</span>
            </div>
            <div className="unlock-item">
              <span className="unlock-icon">🎨</span>
              <span className="unlock-name">Art Corner</span>
              <span className="unlock-status locked">Creative Lv.5</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AvatarOfficePage;
