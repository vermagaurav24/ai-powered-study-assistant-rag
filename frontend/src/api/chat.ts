import { apiRequest } from "./client";
import type {
  ChatRequest,
  ChatResponse,
  ConversationResponse,
  ConversationMessageResponse,
} from "../types/chat";

export async function askQuestion(
  request: ChatRequest,
): Promise<ChatResponse> {
  return apiRequest<ChatResponse>("/chat/ask", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function getConversations(): Promise<ConversationResponse[]> {
  return apiRequest<ConversationResponse[]>("/conversations");
}

export async function getConversationMessages(
  conversationId: string,
): Promise<ConversationMessageResponse[]> {
  return apiRequest<ConversationMessageResponse[]>(
    `/conversations/${conversationId}/messages`,
  );
}