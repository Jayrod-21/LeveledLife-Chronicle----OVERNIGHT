// LeveledLife Chronicle — TypeScript Type Definitions
// Version: v0.5.0
//
// Central type definitions shared across all frontend components.
// These mirror the backend Pydantic schemas.

/** XP progress info for displaying progress bars */
export interface XPProgress {
  current_xp: number;
  current_level: number;
  xp_for_current_level: number;
  xp_for_next_level: number;
  xp_in_level: number;
  xp_needed_for_next: number;
  progress_percent: number;
}

/** Summary of a single skill */
export interface SkillSummary {
  domain: string;
  name: string;
  level: number;
  xp: number;
  progress?: XPProgress;
}

/** Full character status from GET /character/status */
export interface CharacterStatus {
  user_id: string;
  display_name: string;
  global_level: number;
  global_xp: number;
  character_class: string | null;
  subclass: string | null;
  global_progress: XPProgress;
  top_skills: SkillSummary[];
  total_achievements: number;
  recent_achievements: AchievementSummary[];
}

/** Brief achievement info for the status screen */
export interface AchievementSummary {
  id: string;
  title: string;
  xp_awarded: number;
  confirmed_at: string | null;
}

/** Full achievement detail */
export interface Achievement {
  id: string;
  title: string;
  description: string | null;
  xp_awarded: number;
  skill_domain: string | null;
  source: string;
  confidence: number | null;
  confirmed_at: string | null;
  created_at: string;
}

/** Journal entry from the API */
export interface JournalEntry {
  id: string;
  user_id: string;
  voice_url: string | null;
  transcript: string | null;
  analysis: JournalAnalysis | null;
  created_at: string;
}

/** Structured analysis from Claude */
export interface JournalAnalysis {
  tone: string;
  emotion_score: {
    positive: number;
    negative: number;
    neutral: number;
  };
  themes: string[];
  achievements: {
    description: string;
    skill_domain: string;
    suggested_xp: number;
    confidence: number;
  }[];
  summary: string;
}

/** Paginated journal timeline */
export interface JournalTimeline {
  entries: JournalEntry[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
}

/** Narrative entry */
export interface NarrativeEntry {
  id: string;
  user_id: string;
  content: string;
  date_range_start: string;
  date_range_end: string;
  created_at: string;
}

/** Questionnaire template from the API */
export interface QuestionnaireTemplate {
  type: string;
  title: string;
  description: string;
  base_xp: number;
  questions: QuestionnaireQuestion[];
}

/** A single question in a questionnaire */
export interface QuestionnaireQuestion {
  id: string;
  text: string;
  type: "text" | "scale" | "multi_select";
  xp_bonus: number;
  min?: number;
  max?: number;
  options?: string[];
}

/** XP log result from POST /xp/log */
export interface XPLogResult {
  xp_awarded: number;
  source: string;
  global_level_up: boolean;
  skill_level_up: boolean;
  class_changed: boolean;
  old_global_level: number | null;
  new_global_level: number | null;
  new_class: string | null;
  global_progress: XPProgress | null;
}

/** Health check response */
export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  database: string;
}
