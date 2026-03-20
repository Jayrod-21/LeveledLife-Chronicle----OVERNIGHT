// LeveledLife Chronicle — Questionnaire Modal Component (P4-05)
// Version: v0.5.0
//
// Modal dialog for daily check-in and weekly review questionnaires.
// Renders questions dynamically from the template and submits responses.

import React, { useEffect, useState } from "react";
import { QuestionnaireTemplate, QuestionnaireQuestion } from "../types";
import { getQuestionnaireTemplate, submitQuestionnaire } from "../services/api";
import "./QuestionnaireModal.css";

interface QuestionnaireModalProps {
  /** "daily" or "weekly" */
  type: "daily" | "weekly";
  /** Called when the modal is closed */
  onClose: () => void;
  /** Called when submission is successful with XP earned */
  onComplete: (xpEarned: number) => void;
}

/**
 * QuestionnaireModal — Full-screen modal for questionnaire input.
 *
 * Fetches the template from the API, renders each question type
 * (text, scale, multi_select), and submits the answers.
 */
const QuestionnaireModal: React.FC<QuestionnaireModalProps> = ({
  type,
  onClose,
  onComplete,
}) => {
  const [template, setTemplate] = useState<QuestionnaireTemplate | null>(null);
  const [answers, setAnswers] = useState<Record<string, string | number | string[]>>({});
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load the questionnaire template on mount
  useEffect(() => {
    getQuestionnaireTemplate(type)
      .then(setTemplate)
      .catch((err) => setError(err.message));
  }, [type]);

  // Update an answer for a specific question
  const setAnswer = (questionId: string, value: string | number | string[]) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  };

  // Submit the questionnaire
  const handleSubmit = async () => {
    setSubmitting(true);
    setError(null);
    try {
      const result = await submitQuestionnaire(type, answers);
      onComplete(result.xp_earned);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  // Render a single question based on its type
  const renderQuestion = (question: QuestionnaireQuestion) => {
    switch (question.type) {
      case "text":
        return (
          <textarea
            className="quest-input quest-textarea"
            placeholder="Type your answer..."
            value={(answers[question.id] as string) || ""}
            onChange={(e) => setAnswer(question.id, e.target.value)}
          />
        );
      case "scale":
        return (
          <div className="quest-scale">
            {Array.from(
              { length: (question.max || 10) - (question.min || 1) + 1 },
              (_, i) => (question.min || 1) + i
            ).map((num) => (
              <button
                key={num}
                className={`quest-scale-btn ${
                  answers[question.id] === num ? "quest-scale-active" : ""
                }`}
                onClick={() => setAnswer(question.id, num)}
              >
                {num}
              </button>
            ))}
          </div>
        );
      case "multi_select":
        return (
          <div className="quest-multi">
            {(question.options || []).map((option) => {
              const selected = ((answers[question.id] as string[]) || []).includes(option);
              return (
                <button
                  key={option}
                  className={`quest-multi-btn ${selected ? "quest-multi-active" : ""}`}
                  onClick={() => {
                    const current = (answers[question.id] as string[]) || [];
                    setAnswer(
                      question.id,
                      selected
                        ? current.filter((o) => o !== option)
                        : [...current, option]
                    );
                  }}
                >
                  {option}
                </button>
              );
            })}
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="modal-header">
          <h2 className="glow-text">{template?.title || "Loading..."}</h2>
          <p className="modal-desc">{template?.description}</p>
          {template && (
            <span className="modal-xp-badge">Base: {template.base_xp} XP</span>
          )}
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        {/* Questions */}
        {template && (
          <div className="modal-body">
            {template.questions.map((q) => (
              <div key={q.id} className="quest-item">
                <label className="quest-label">
                  {q.text}
                  <span className="quest-xp-hint">+{q.xp_bonus} XP</span>
                </label>
                {renderQuestion(q)}
              </div>
            ))}
          </div>
        )}

        {/* Error display */}
        {error && <p className="modal-error">{error}</p>}

        {/* Submit button */}
        <div className="modal-footer">
          <button
            className="btn-primary"
            onClick={handleSubmit}
            disabled={submitting}
          >
            {submitting ? "Submitting..." : "Submit & Earn XP"}
          </button>
        </div>
      </div>
    </div>
  );
};

export default QuestionnaireModal;
