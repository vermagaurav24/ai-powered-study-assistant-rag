
import { apiRequest } from "./client";
import type {
  SummaryResponse,
  RevisionNotesResponse,
  StudyContentRequest,
  FlashcardRequest,
  FlashcardResponse,
  QuizRequest,
  QuizResponse,
} from "../types/chat";

export async function generateSummary(
  request: StudyContentRequest,
): Promise<SummaryResponse> {
  return apiRequest<SummaryResponse>("/conversations/summary", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function generateRevisionNotes(
  request: StudyContentRequest,
): Promise<RevisionNotesResponse> {
  return apiRequest<RevisionNotesResponse>("/conversations/revision-notes", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function generateFlashcards(
  request: FlashcardRequest,
): Promise<FlashcardResponse> {
  return apiRequest<FlashcardResponse>("/conversations/flashcards", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function generateQuiz(
  request: QuizRequest,
): Promise<QuizResponse> {
  return apiRequest<QuizResponse>("/conversations/quiz", {
    method: "POST",
    body: JSON.stringify(request),
  });
}