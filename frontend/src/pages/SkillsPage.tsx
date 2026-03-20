// LeveledLife Chronicle — Skills Page (P7-04, P7-08)
// Version: v0.5.0
//
// Displays skill trees organized by domain. Phase 7 will add
// interactive D3.js visualization; this is the initial list view.

import React, { useEffect, useState } from "react";
import { CharacterStatus, SkillSummary } from "../types";
import { getCharacterStatus } from "../services/api";
import XPBar from "../components/XPBar";
import "./SkillsPage.css";

/** Skill domain icons */
const DOMAIN_ICONS: Record<string, string> = {
  Business: "♛",
  Strategy: "♜",
  Technical: "⚙",
  Creative: "✦",
  Fitness: "♥",
  Finance: "◆",
  Learning: "◈",
  Research: "◇",
};

/**
 * SkillsPage — View all skills organized by domain.
 */
const SkillsPage: React.FC = () => {
  const [skills, setSkills] = useState<SkillSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeDomain, setActiveDomain] = useState<string | null>(null);

  useEffect(() => {
    getCharacterStatus()
      .then((status) => setSkills(status.top_skills))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  // Group skills by domain
  const domains = skills.reduce<Record<string, SkillSummary[]>>((acc, skill) => {
    if (!acc[skill.domain]) acc[skill.domain] = [];
    acc[skill.domain].push(skill);
    return acc;
  }, {});

  const allDomains = Object.keys(DOMAIN_ICONS);

  return (
    <div className="skills-page">
      <h1 className="page-title glow-text">Skill Trees</h1>

      {/* Domain Filter */}
      <div className="domain-filter">
        <button
          className={`domain-btn ${!activeDomain ? "domain-active" : ""}`}
          onClick={() => setActiveDomain(null)}
        >
          All
        </button>
        {allDomains.map((domain) => (
          <button
            key={domain}
            className={`domain-btn ${activeDomain === domain ? "domain-active" : ""}`}
            onClick={() => setActiveDomain(domain)}
          >
            {DOMAIN_ICONS[domain]} {domain}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="page-loading">Loading skills...</div>
      ) : skills.length === 0 ? (
        <div className="empty-state">
          No skills leveled yet. Log XP with a skill domain to see your skill trees grow!
        </div>
      ) : (
        <div className="skill-domain-list">
          {(activeDomain ? [activeDomain] : Object.keys(domains)).map((domain) => (
            <div key={domain} className="domain-section glow-box">
              <h2 className="domain-title">
                <span className="domain-icon">{DOMAIN_ICONS[domain] || "●"}</span>
                {domain}
              </h2>
              {(domains[domain] || []).map((skill) => (
                <div key={skill.name} className="skill-item">
                  <div className="skill-item-header">
                    <span className="skill-item-name">{skill.name}</span>
                    <span className="skill-item-level">Lv. {skill.level}</span>
                  </div>
                  {skill.progress && (
                    <XPBar progress={skill.progress} variant="green" showNumbers />
                  )}
                </div>
              ))}
            </div>
          ))}
        </div>
      )}

      {/* Placeholder for future D3.js tree visualization */}
      <div className="tree-viz-placeholder glow-box">
        <p className="viz-label">Interactive Skill Tree Visualization</p>
        <p className="viz-hint">Coming in Phase 7 — D3.js/React Flow integration</p>
      </div>
    </div>
  );
};

export default SkillsPage;
