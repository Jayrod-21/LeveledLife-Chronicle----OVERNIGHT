// LeveledLife Chronicle — API Service Layer (P4-07)
// Version: v0.5.0
//
// Centralized API client for all backend communication.
// All components use this service instead of making direct fetch calls.

import {
  CharacterStatus,
  Achievement,
  JournalEntry,
  JournalTimeline,
  NarrativeEntry,
  QuestionnaireTemplate,
  XPLogResult,
  HealthStatus,
} from "../types";

// Base URL for the backend API — configured via environment variable
const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

/**
 * Generic fetch wrapper with error handling.
 * Throws an error with the response status if the request fails.
 */
async function apiFetch<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const errorBody = await response.text();
    throw new Error(`API Error ${response.status}: ${errorBody}`);
  }

  return response.json();
}

// ---- Health ----

export async function getHealth(): Promise<HealthStatus> {
  return apiFetch<HealthStatus>("/health");
}

// ---- Character Status ----

export async function getCharacterStatus(): Promise<CharacterStatus> {
  return apiFetch<CharacterStatus>("/character/status");
}

// ---- XP ----

export async function logXP(
  xpAmount: number,
  skillDomain?: string,
  skillName?: string,
  source: string = "manual"
): Promise<XPLogResult> {
  return apiFetch<XPLogResult>("/xp/log", {
    method: "POST",
    body: JSON.stringify({
      xp_amount: xpAmount,
      skill_domain: skillDomain,
      skill_name: skillName,
      source,
    }),
  });
}

// ---- Achievements ----

export async function getAchievements(
  status?: "pending" | "confirmed"
): Promise<Achievement[]> {
  const query = status ? `?status=${status}` : "";
  return apiFetch<Achievement[]>(`/achievements${query}`);
}

export async function createAchievement(data: {
  title: string;
  description?: string;
  xp_awarded: number;
  skill_domain?: string;
  auto_confirm?: boolean;
}): Promise<Achievement> {
  return apiFetch<Achievement>("/achievements", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function confirmAchievement(
  achievementId: string
): Promise<{ achievement_id: string; title: string; xp_awarded: number }> {
  return apiFetch(`/achievements/${achievementId}/confirm`, {
    method: "POST",
  });
}

// ---- Questionnaires ----

export async function getQuestionnaireTemplate(
  type: "daily" | "weekly"
): Promise<QuestionnaireTemplate> {
  return apiFetch<QuestionnaireTemplate>(`/questionnaire/template/${type}`);
}

export async function submitQuestionnaire(
  responseType: "daily" | "weekly",
  responses: Record<string, string | number | string[]>
): Promise<{ questionnaire_id: string; xp_earned: number }> {
  return apiFetch(`/questionnaire/submit`, {
    method: "POST",
    body: JSON.stringify({
      response_type: responseType,
      responses,
    }),
  });
}

// ---- Journal ----

export async function getJournalEntries(
  limit: number = 20,
  offset: number = 0
): Promise<JournalEntry[]> {
  return apiFetch<JournalEntry[]>(
    `/journal/entries?limit=${limit}&offset=${offset}`
  );
}

export async function getJournalEntry(entryId: string): Promise<JournalEntry> {
  return apiFetch<JournalEntry>(`/journal/entries/${entryId}`);
}

export async function createJournalEntry(
  transcript: string
): Promise<JournalEntry> {
  return apiFetch<JournalEntry>("/journal/entries", {
    method: "POST",
    body: JSON.stringify({ transcript }),
  });
}

export async function deleteJournalEntry(entryId: string): Promise<void> {
  await apiFetch(`/journal/entries/${entryId}`, { method: "DELETE" });
}

export async function getJournalTimeline(
  page: number = 1,
  pageSize: number = 10
): Promise<JournalTimeline> {
  return apiFetch<JournalTimeline>(
    `/journal/timeline?page=${page}&page_size=${pageSize}`
  );
}

export async function uploadAudio(file: File): Promise<JournalEntry> {
  const formData = new FormData();
  formData.append("file", file);

  const url = `${API_BASE}/journal/upload-audio`;
  const response = await fetch(url, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Upload failed: ${response.status}`);
  }

  return response.json();
}

// ---- Narratives ----

export async function generateNarrative(
  days: number = 30
): Promise<NarrativeEntry> {
  return apiFetch<NarrativeEntry>(
    `/journal/narrative/generate?days=${days}`,
    { method: "POST" }
  );
}

export async function getNarratives(
  limit: number = 10
): Promise<NarrativeEntry[]> {
  return apiFetch<NarrativeEntry[]>(`/journal/narratives?limit=${limit}`);
}
