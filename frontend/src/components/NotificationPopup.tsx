// LeveledLife Chronicle — Notification Popup Component (P4-08, P4-09)
// Version: v0.5.0
//
// System-style notification popup inspired by Solo Leveling's
// quest completion popups. Used for level-ups and achievement unlocks.

import React, { useEffect, useState } from "react";
import "./NotificationPopup.css";

/** Props for the notification popup */
interface NotificationPopupProps {
  /** Type determines the icon and color scheme */
  type: "level-up" | "achievement" | "class-change" | "info";
  /** Main title text */
  title: string;
  /** Optional subtitle/description */
  subtitle?: string;
  /** How long to show the popup (ms). 0 = manual dismiss only. */
  duration?: number;
  /** Called when the popup is dismissed */
  onDismiss?: () => void;
}

/**
 * NotificationPopup — Solo Leveling-style system notification.
 *
 * Slides in from the top, displays with a glow effect, and
 * auto-dismisses after the specified duration.
 */
const NotificationPopup: React.FC<NotificationPopupProps> = ({
  type,
  title,
  subtitle,
  duration = 4000,
  onDismiss,
}) => {
  const [visible, setVisible] = useState(true);
  const [exiting, setExiting] = useState(false);

  // Auto-dismiss after duration
  useEffect(() => {
    if (duration > 0) {
      const timer = setTimeout(() => {
        setExiting(true);
        setTimeout(() => {
          setVisible(false);
          onDismiss?.();
        }, 400); // Wait for exit animation
      }, duration);
      return () => clearTimeout(timer);
    }
  }, [duration, onDismiss]);

  if (!visible) return null;

  // Pick the icon based on notification type
  const icons: Record<string, string> = {
    "level-up": "⬆",
    achievement: "★",
    "class-change": "◆",
    info: "●",
  };

  return (
    <div className={`notification-popup notification-${type} ${exiting ? "notification-exit" : ""}`}>
      <div className="notification-icon">{icons[type]}</div>
      <div className="notification-content">
        <div className="notification-title">{title}</div>
        {subtitle && <div className="notification-subtitle">{subtitle}</div>}
      </div>
      <button
        className="notification-close"
        onClick={() => {
          setExiting(true);
          setTimeout(() => {
            setVisible(false);
            onDismiss?.();
          }, 400);
        }}
      >
        ×
      </button>
    </div>
  );
};

export default NotificationPopup;
