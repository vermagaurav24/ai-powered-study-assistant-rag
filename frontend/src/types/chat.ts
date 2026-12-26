export type ChatDifficulty =
  | "beginner"
  | "exam"
  | "interview"
  | "expert";

export interface ChatRequest {
  query: string;
  conversation_id?: string | null;
  top_k?: number;
  document_id?: string | null;
  difficulty?: ChatDifficulty;
  subject?: string | null;
  chapter?: string | null;
  author?: string | null;
  tags?: string[];
}

export interface ChatSource {
  chunk_id: string;
  parent_id: string;
  document_id: string;
  owner_id: string;
  filename: string;
  page_number: number;
  chunk_index: number;
  score: number;
}

export interface ChatGrounding {
  grounded: boolean;
  confidence: number;
  unsupported_claims: string[];
}

export interface ChatResponse {
  conversation_id: string;
  answer: string;
  rewritten_query: string;
  sources: ChatSource[];
  grounding: ChatGrounding;
}

export interface CreateConversationRequest {
  title?: string | null;
}

export interface ConversationResponse {
  id: string;
  title: string | null;
  created_at: string;
  updated_at: string;
}

export interface StudyContentRequest {
  document_id: string;
}

export interface SummaryResponse {
  document_id: string;
  summary: string;
}

export interface RevisionNotesResponse {
  document_id: string;
  notes: string;
}

export interface FlashcardRequest {
  document_id: string;
  count?: number;
}

export interface Flashcard {
  question: string;
  answer: string;
}

export interface FlashcardResponse {
  document_id: string;
  flashcards: Flashcard[];
}

export type QuizDifficulty = "easy" | "medium" | "hard";

export interface QuizRequest {
  document_id: string;
  count?: number;
  difficulty?: QuizDifficulty;
}

export interface QuizQuestion {
  question: string;
  options: string[];
  correct_answer: string;
  explanation: string;
}

export interface QuizResponse {
  document_id: string;
  questions: QuizQuestion[];
}

export interface ConversationMessageResponse {
  id: string;
  conversation_id: string;
  role: string;
  content: string;
  created_at: string;
}

export interface ChatDisplayMessage {
  id: string;
  role: string;
  content: string;
  created_at: string;
  response?: ChatResponse;
}