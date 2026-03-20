// LeveledLife Chronicle — Navigation Component (P4-03)
// Version: v0.5.0
//
// Bottom navigation bar for the main app shell.
// Pages: Status | Skills | Journal | Avatar/Office | Achievements | Chronicle

import React from "react";
import "./Navigation.css";

/** Nav item definition */
interface NavItem {
  id: string;
  label: string;
  icon: string;
}

/** Available navigation pages */
const NAV_ITEMS: NavItem[] = [
  { id: "status", label: "Status", icon: "◈" },
  { id: "skills", label: "Skills", icon: "⬡" },
  { id: "journal", label: "Journal", icon: "✎" },
  { id: "avatar", label: "Avatar", icon: "♚" },
  { id: "achievements", label: "Achieve", icon: "★" },
  { id: "chronicle", label: "Chronicle", icon: "📜" },
];

interface NavigationProps {
  /** Currently active page */
  activePage: string;
  /** Called when a nav item is clicked */
  onNavigate: (pageId: string) => void;
}

/**
 * Navigation — Bottom nav bar with icon-label buttons.
 *
 * The active page gets a glowing accent indicator.
 */
const Navigation: React.FC<NavigationProps> = ({ activePage, onNavigate }) => {
  return (
    <nav className="main-nav">
      {NAV_ITEMS.map((item) => (
        <button
          key={item.id}
          className={`nav-item ${activePage === item.id ? "nav-active" : ""}`}
          onClick={() => onNavigate(item.id)}
        >
          <span className="nav-icon">{item.icon}</span>
          <span className="nav-label">{item.label}</span>
        </button>
      ))}
    </nav>
  );
};

export default Navigation;
