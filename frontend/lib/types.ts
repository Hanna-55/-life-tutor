export interface Event {
  id: string;
  user_id: string;
  type: "life_event" | "decision";
  category: string | null;
  title: string;
  description: string | null;
  event_date: string;
  end_date: string | null;
  motivation: string | null;
  outcome: string | null;
  lessons_learned: string | null;
  prediction: string | null;
  actual_result: string | null;
  risk_assessment: string | null;
  prediction_accuracy: number | null;
  review_date: string | null;
  tags: string[];
  importance: number;
  created_at: string;
  updated_at: string;
}

export interface LongTermMemory {
  id: string;
  user_id: string;
  category: string;
  content: string;
  evidence_type: "explicit" | "inferred";
  confidence: number;
  source_event_ids: string[];
  supporting_count: number;
  contradicting_count: number;
  created_at: string;
  updated_at: string;
}

export interface ShortTermItem {
  id: string;
  user_id: string;
  type: "goal" | "activity" | "thought";
  content: string;
  related_event_id: string | null;
  expires_at: string;
  created_at: string;
}

export interface Insight {
  id: string;
  user_id: string;
  title: string;
  content: string;
  category: string | null;
  period_start: string | null;
  period_end: string | null;
  source_event_ids: string[] | null;
  source_memory_ids: string[] | null;
  created_at: string;
}

export interface ChatResponse {
  reply: string;
  sources: string[];
}

export interface Conversation {
  id: string;
  title: string;
  messages: { role: "user" | "assistant"; content: string; sources?: string[] }[];
  created_at: string;
}

export interface ConversationListItem {
  id: string;
  title: string;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export interface DecisionAnalysis {
  prediction_accuracy: string;
  decision_patterns: string;
  recurring_errors: string;
  success_strategies: string;
  summary: string;
}
