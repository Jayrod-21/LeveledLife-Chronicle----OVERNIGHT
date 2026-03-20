// LeveledLife Chronicle — XP Progress Bar Component (P4-04a)
// Version: v0.5.0
//
// Animated XP progress bar with glow effect.
// Used for both global XP and individual skill XP display.

import React from "react";
import { XPProgress } from "../types";
import "./XPBar.css";

/** Props for the XP progress bar */
interface XPBarProps {
  /** XP progress data from the API */
  progress: XPProgress;
  /** Optional label displayed above the bar */
  label?: string;
  /** Color variant — "blue" (default) for global, "green" for skills */
  variant?: "blue" | "green" | "purple";
  /** Whether to show the numeric XP values */
  showNumbers?: boolean;
}

/**
 * XPBar — Animated progress bar with glow effect.
 *
 * Displays current XP progress toward the next level.
 * The bar fills left-to-right with a glowing accent color.
 */
const XPBar: React.FC<XPBarProps> = ({
  progress,
  label,
  variant = "blue",
  showNumbers = true,
}) => {
  // Clamp progress percentage between 0 and 100
  const percent = Math.min(Math.max(progress.progress_percent, 0), 100);

  return (
    <div className="xp-bar-container">
      {/* Label and level display */}
      {label && (
        <div className="xp-bar-header">
          <span className="xp-bar-label">{label}</span>
          <span className="xp-bar-level">Lv. {progress.current_level}</span>
        </div>
      )}

      {/* The progress bar itself */}
      <div className="xp-bar-track">
        <div
          className={`xp-bar-fill xp-bar-${variant}`}
          style={{ width: `${percent}%` }}
        />
      </div>

      {/* Numeric XP display below the bar */}
      {showNumbers && (
        <div className="xp-bar-numbers">
          <span>{progress.xp_in_level.toLocaleString()} XP</span>
          <span>{progress.xp_needed_for_next.toLocaleString()} XP needed</span>
        </div>
      )}
    </div>
  );
};

export default XPBar;
