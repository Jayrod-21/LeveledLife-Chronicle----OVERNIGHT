// LeveledLife Chronicle — Journal Page (P4-03)
// Version: v0.5.0
//
// Journal entry list, text entry creation, and voice upload.

import React, { useEffect, useState } from "react";
import { JournalEntry } from "../types";
import { getJournalEntries, createJournalEntry, deleteJournalEntry } from "../services/api";
import "./JournalPage.css";

/**
 * JournalPage — View, create, and manage journal entries.
 */
const JournalPage: React.FC = () => {
  const [entries, setEntries] = useState<JournalEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [newEntry, setNewEntry] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  useEffect(() => {
    loadEntries();
  }, []);

  const loadEntries = () => {
    setLoading(true);
    getJournalEntries(20, 0)
      .then(setEntries)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  const handleSubmit = async () => {
    if (!newEntry.trim()) return;
    setSubmitting(true);
    try {
      await createJournalEntry(newEntry);
      setNewEntry("");
      loadEntries(); // Refresh the list
    } catch (err) {
      console.error("Failed to create entry:", err);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (entryId: string) => {
    try {
      await deleteJournalEntry(entryId);
      setEntries((prev) => prev.filter((e) => e.id !== entryId));
    } catch (err) {
      console.error("Failed to delete entry:", err);
    }
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  return (
    <div className="journal-page">
      <h1 className="page-title glow-text">Journal</h1>

      {/* New Entry Form */}
      <div className="journal-compose glow-box">
        <textarea
          className="journal-textarea"
          placeholder="What happened today? What did you accomplish?"
          value={newEntry}
          onChange={(e) => setNewEntry(e.target.value)}
          rows={4}
        />
        <button
          className="btn-primary"
          onClick={handleSubmit}
          disabled={submitting || !newEntry.trim()}
        >
          {submitting ? "Analyzing..." : "Log Entry"}
        </button>
      </div>

      {/* Entry List */}
      {loading ? (
        <div className="page-loading">Loading entries...</div>
      ) : entries.length === 0 ? (
        <div className="empty-state">
          No journal entries yet. Start by writing about your day above!
        </div>
      ) : (
        <div className="journal-list">
          {entries.map((entry) => (
            <div
              key={entry.id}
              className={`journal-entry-card glow-box ${expandedId === entry.id ? "entry-expanded" : ""}`}
            >
              {/* Entry Header */}
              <div
                className="entry-header"
                onClick={() => setExpandedId(expandedId === entry.id ? null : entry.id)}
              >
                <div className="entry-meta">
                  <span className="entry-date">{formatDate(entry.created_at)}</span>
                  {entry.analysis?.tone && (
                    <span className="entry-tone">{entry.analysis.tone}</span>
                  )}
                </div>
                {entry.analysis?.themes && (
                  <div className="entry-themes">
                    {entry.analysis.themes.slice(0, 3).map((theme) => (
                      <span key={theme} className="theme-tag">{theme}</span>
                    ))}
                  </div>
                )}
              </div>

              {/* Summary or Transcript Preview */}
              <p className="entry-summary">
                {entry.analysis?.summary || entry.transcript?.slice(0, 150) || "No content"}
              </p>

              {/* Expanded Details */}
              {expandedId === entry.id && (
                <div className="entry-details">
                  {/* Full transcript */}
                  {entry.transcript && (
                    <div className="detail-section">
                      <h4>Full Entry</h4>
                      <p className="detail-text">{entry.transcript}</p>
                    </div>
                  )}

                  {/* Emotion scores */}
                  {entry.analysis?.emotion_score && (
                    <div className="detail-section">
                      <h4>Emotion Analysis</h4>
                      <div className="emotion-bars">
                        <div className="emotion-row">
                          <span>Positive</span>
                          <div className="emotion-bar">
                            <div
                              className="emotion-fill emotion-positive"
                              style={{ width: `${entry.analysis.emotion_score.positive * 100}%` }}
                            />
                          </div>
                        </div>
                        <div className="emotion-row">
                          <span>Negative</span>
                          <div className="emotion-bar">
                            <div
                              className="emotion-fill emotion-negative"
                              style={{ width: `${entry.analysis.emotion_score.negative * 100}%` }}
                            />
                          </div>
                        </div>
                        <div className="emotion-row">
                          <span>Neutral</span>
                          <div className="emotion-bar">
                            <div
                              className="emotion-fill emotion-neutral"
                              style={{ width: `${entry.analysis.emotion_score.neutral * 100}%` }}
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Achievements detected */}
                  {entry.analysis?.achievements && entry.analysis.achievements.length > 0 && (
                    <div className="detail-section">
                      <h4>Achievements Detected</h4>
                      {entry.analysis.achievements.map((ach, i) => (
                        <div key={i} className="detected-achievement">
                          <span>{ach.description}</span>
                          <span className="det-xp">+{ach.suggested_xp} XP</span>
                        </div>
                      ))}
                    </div>
                  )}

                  <button
                    className="delete-btn"
                    onClick={() => handleDelete(entry.id)}
                  >
                    Delete Entry
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default JournalPage;
