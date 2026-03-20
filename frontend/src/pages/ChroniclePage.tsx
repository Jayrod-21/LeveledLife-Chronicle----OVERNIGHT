// LeveledLife Chronicle — Chronicle Page (P8)
// Version: v0.5.0
//
// Timeline view of journal history and AI-generated narrative prose.

import React, { useEffect, useState } from "react";
import { JournalTimeline, NarrativeEntry } from "../types";
import { getJournalTimeline, getNarratives, generateNarrative } from "../services/api";
import "./ChroniclePage.css";

/**
 * ChroniclePage — Autobiography view with journal timeline and narrative.
 */
const ChroniclePage: React.FC = () => {
  const [timeline, setTimeline] = useState<JournalTimeline | null>(null);
  const [narratives, setNarratives] = useState<NarrativeEntry[]>([]);
  const [view, setView] = useState<"narrative" | "timeline">("narrative");
  const [page, setPage] = useState(1);
  const [generating, setGenerating] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (view === "timeline") {
      loadTimeline();
    }
  }, [page, view]);

  const loadData = () => {
    setLoading(true);
    Promise.all([
      getNarratives(),
      getJournalTimeline(1, 10),
    ])
      .then(([narr, tl]) => {
        setNarratives(narr);
        setTimeline(tl);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  const loadTimeline = () => {
    getJournalTimeline(page, 10)
      .then(setTimeline)
      .catch(console.error);
  };

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const narrative = await generateNarrative(30);
      setNarratives((prev) => [narrative, ...prev]);
    } catch (err) {
      console.error("Failed to generate narrative:", err);
    } finally {
      setGenerating(false);
    }
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString("en-US", {
      month: "long",
      day: "numeric",
      year: "numeric",
    });
  };

  return (
    <div className="chronicle-page">
      <h1 className="page-title glow-text">Chronicle</h1>

      {/* View Toggle */}
      <div className="view-toggle">
        <button
          className={`toggle-btn ${view === "narrative" ? "toggle-active" : ""}`}
          onClick={() => setView("narrative")}
        >
          Narrative
        </button>
        <button
          className={`toggle-btn ${view === "timeline" ? "toggle-active" : ""}`}
          onClick={() => setView("timeline")}
        >
          Timeline
        </button>
      </div>

      {loading ? (
        <div className="page-loading">Loading chronicle...</div>
      ) : view === "narrative" ? (
        /* ---- Narrative View ---- */
        <div className="narrative-section">
          <button
            className="btn-primary generate-btn"
            onClick={handleGenerate}
            disabled={generating}
          >
            {generating ? "Generating narrative..." : "Generate New Narrative"}
          </button>

          {narratives.length === 0 ? (
            <div className="empty-state">
              No narratives yet. Generate one from your journal entries!
            </div>
          ) : (
            narratives.map((narr) => (
              <div key={narr.id} className="narrative-card glow-box">
                <div className="narrative-header">
                  <span className="narrative-dates">
                    {formatDate(narr.date_range_start)} — {formatDate(narr.date_range_end)}
                  </span>
                  <span className="narrative-created">
                    Generated: {formatDate(narr.created_at)}
                  </span>
                </div>
                <div className="narrative-content">
                  {narr.content.split("\n\n").map((para, i) => (
                    <p key={i}>{para}</p>
                  ))}
                </div>
              </div>
            ))
          )}
        </div>
      ) : (
        /* ---- Timeline View ---- */
        <div className="timeline-section">
          {timeline && timeline.entries.length > 0 ? (
            <>
              <div className="timeline-entries">
                {timeline.entries.map((entry) => (
                  <div key={entry.id} className="timeline-entry glow-box">
                    <div className="timeline-dot" />
                    <div className="timeline-content">
                      <span className="timeline-date">
                        {formatDate(entry.created_at)}
                      </span>
                      {entry.analysis?.tone && (
                        <span className="timeline-tone">{entry.analysis.tone}</span>
                      )}
                      <p className="timeline-summary">
                        {entry.analysis?.summary || entry.transcript?.slice(0, 200) || "No content"}
                      </p>
                      {entry.analysis?.themes && (
                        <div className="timeline-themes">
                          {entry.analysis.themes.map((theme) => (
                            <span key={theme} className="theme-tag">{theme}</span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              {/* Pagination */}
              <div className="timeline-pagination">
                <button
                  className="page-btn"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Previous
                </button>
                <span className="page-info">
                  Page {timeline.page} ({timeline.total} entries)
                </span>
                <button
                  className="page-btn"
                  disabled={!timeline.has_more}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </button>
              </div>
            </>
          ) : (
            <div className="empty-state">
              No journal entries yet. Start journaling to build your timeline!
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ChroniclePage;
