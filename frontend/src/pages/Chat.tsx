import { useEffect, useState, type SyntheticEvent } from "react";

import {
  askQuestion,
  getConversations,
  getConversationMessages,
} from "../api/chat";

import { getDocuments } from "../api/documents";

import type {
  ChatDifficulty,
  ChatDisplayMessage,
  ConversationResponse,
} from "../types/chat";

import type { DocumentResponse } from "../types/documents";

interface ChatProps {
  onBack: () => void;
}

function Chat({ onBack }: ChatProps) {
  const [query, setQuery] = useState("");

  const [difficulty, setDifficulty] =
    useState<ChatDifficulty>("beginner");

  const [topK, setTopK] = useState(5);

  const [documentId, setDocumentId] = useState("");

  const [documents, setDocuments] = useState<DocumentResponse[]>([]);

  const [conversations, setConversations] =
    useState<ConversationResponse[]>([]);

  const [conversationId, setConversationId] =
    useState<string | null>(null);

  const [messages, setMessages] = useState<ChatDisplayMessage[]>([]);

  const [loading, setLoading] = useState(false);
  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [loadingHistory, setLoadingHistory] = useState(true);

  const [error, setError] = useState("");

  useEffect(() => {
    async function loadInitialData() {
      try {
        const documentData = await getDocuments();
        setDocuments(documentData);
      } catch {
        // Chat can still work without the document selector.
      } finally {
        setLoadingDocuments(false);
      }

      try {
        const conversationData = await getConversations();
        setConversations(conversationData);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load conversation history.",
        );
      } finally {
        setLoadingHistory(false);
      }
    }

    void loadInitialData();
  }, []);

  async function handleSelectConversation(id: string) {
    try {
      setLoadingHistory(true);
      setError("");

      const history = await getConversationMessages(id);

      const formattedMessages: ChatDisplayMessage[] =
        history.map((message) => ({
          id: message.id,
          role: message.role,
          content: message.content,
          created_at: message.created_at,
        }));

      setMessages(formattedMessages);
      setConversationId(id);
      setQuery("");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load conversation.",
      );
    } finally {
      setLoadingHistory(false);
    }
  }

  function startNewConversation() {
    setConversationId(null);
    setMessages([]);
    setQuery("");
    setError("");
  }

  async function handleSubmit(
    event: SyntheticEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    const cleanQuery = query.trim();

    if (!cleanQuery) {
      setError("Please enter a question.");
      return;
    }

    if (cleanQuery.length > 2000) {
      setError("Your question cannot exceed 2000 characters.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result = await askQuestion({
        query: cleanQuery,
        conversation_id: conversationId,
        top_k: topK,
        document_id: documentId || null,
        difficulty,
      });

      const timestamp = new Date().toISOString();

      const userMessage: ChatDisplayMessage = {
        id: `user-${Date.now()}`,
        role: "user",
        content: cleanQuery,
        created_at: timestamp,
      };

      const assistantMessage: ChatDisplayMessage = {
        id: `assistant-${Date.now()}`,
        role: "assistant",
        content: result.answer,
        created_at: timestamp,
        response: result,
      };

      setConversationId(result.conversation_id);

      setMessages((previous) => [
        ...previous,
        userMessage,
        assistantMessage,
      ]);

      setQuery("");

      try {
        const updatedConversations = await getConversations();
        setConversations(updatedConversations);
      } catch {
        // The answer remains visible if history refresh fails.
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to get an answer.",
      );
    } finally {
      setLoading(false);
    }
  }

  function formatConversationDate(date: string) {
    return new Date(date).toLocaleDateString(undefined, {
      day: "numeric",
      month: "short",
      year: "numeric",
    });
  }

  return (
    <div className="study-chat-page">

      {/* Chat history */}

      <aside className="study-chat-history">
        <div className="study-chat-history-header">
          <div>
            <p className="study-chat-eyebrow">YOUR WORKSPACE</p>
            <h2>Conversations</h2>
          </div>

          <div className="study-chat-history-icon">💬</div>
        </div>

        <button
          type="button"
          className="study-chat-new-button"
          onClick={startNewConversation}
          disabled={loading}
        >
          <span>＋</span> New conversation
        </button>

        <div className="study-chat-history-list">
          <p className="study-chat-list-label">RECENT CHATS</p>

          {loadingHistory ? (
            <p className="study-chat-history-message">
              Loading conversations...
            </p>
          ) : conversations.length === 0 ? (
            <div className="study-chat-history-empty">
              <span>🗨️</span>
              <p>No previous conversations.</p>
              <small>Start a new chat to begin studying.</small>
            </div>
          ) : (
            conversations.map((conversation) => (
              <button
                type="button"
                key={conversation.id}
                className={`study-chat-history-item ${
                  conversationId === conversation.id
                    ? "selected"
                    : ""
                }`}
                onClick={() =>
                  void handleSelectConversation(conversation.id)
                }
                disabled={loading || loadingHistory}
              >
                <span className="history-item-icon">💬</span>

                <span className="history-item-content">
                  <strong>
                    {conversation.title || "Untitled Conversation"}
                  </strong>

                  <small>
                    {formatConversationDate(conversation.updated_at)}
                  </small>
                </span>
              </button>
            ))
          )}
        </div>

        <div className="study-chat-history-footer">
          <span>📚</span>
          Your personal learning space
        </div>
      </aside>

      {/* Main chat area */}

      <section className="study-chat-main">

        <div className="study-chat-header">
          <div>
            <p className="study-chat-eyebrow">AI POWERED LEARNING</p>
            <h1>AI Study Chat</h1>
            <p>Ask questions and learn from your study materials.</p>
          </div>

          <div className="study-chat-ai-badge">
            <span className="study-chat-online-dot"></span>
            AI Assistant
          </div>
        </div>

        {/* Study settings */}

        <section className="study-chat-settings">
          <div className="study-chat-settings-title">
            <span>⚙️</span>
            <div>
              <h3>Study preferences</h3>
              <p>Customize how the AI answers your questions.</p>
            </div>
          </div>

          <div className="study-chat-settings-grid">
            <div className="study-chat-setting-field">
              <label htmlFor="chat-document">Study document</label>

              <select
                id="chat-document"
                value={documentId}
                onChange={(event) =>
                  setDocumentId(event.target.value)
                }
                disabled={loadingDocuments}
              >
                <option value="">All indexed documents</option>

                {documents
                  .filter((doc) => doc.status === "indexed")
                  .map((doc) => (
                    <option key={doc.id} value={doc.id}>
                      {doc.original_filename}
                    </option>
                  ))}
              </select>
            </div>

            <div className="study-chat-setting-field">
              <label htmlFor="chat-difficulty">Answer style</label>

              <select
                id="chat-difficulty"
                value={difficulty}
                onChange={(event) =>
                  setDifficulty(event.target.value as ChatDifficulty)
                }
              >
                <option value="beginner">Beginner friendly</option>
                <option value="exam">Exam preparation</option>
                <option value="interview">Interview</option>
                <option value="expert">Expert level</option>
              </select>
            </div>

            <div className="study-chat-setting-field study-chat-range-field">
              <label htmlFor="chat-top-k">
                Retrieved chunks <strong>{topK}</strong>
              </label>

              <input
                id="chat-top-k"
                type="range"
                min={1}
                max={10}
                value={topK}
                onChange={(event) =>
                  setTopK(Number(event.target.value))
                }
              />
            </div>
          </div>
        </section>

        {/* Messages */}

        <section className="study-chat-messages" aria-live="polite">

          {loadingHistory ? (
            <div className="study-chat-empty">
              <div className="study-chat-empty-icon">⏳</div>
              <h3>Loading conversation</h3>
              <p>Please wait while your messages are loaded.</p>
            </div>
          ) : messages.length === 0 ? (
            <div className="study-chat-empty">
              <div className="study-chat-empty-icon">🤖</div>
              <h3>What would you like to learn today?</h3>
              <p>
                Ask a question about your uploaded documents and
                let your AI study assistant help you understand it.
              </p>

              <div className="study-chat-suggestions">
                <span>Explain a difficult concept</span>
                <span>Summarize a chapter</span>
                <span>Help me prepare for an exam</span>
              </div>
            </div>
          ) : (
            messages.map((message) => (
              <article
                key={message.id}
                className={`study-chat-message ${
                  message.role === "user"
                    ? "study-chat-user"
                    : "study-chat-assistant"
                }`}
              >
                <div className="study-chat-message-avatar">
                  {message.role === "user" ? "👤" : "🤖"}
                </div>

                <div className="study-chat-message-content">
                  <div className="study-chat-message-heading">
                    <strong>
                      {message.role === "user" ? "You" : "AI Assistant"}
                    </strong>

                    <small>
                      {new Date(message.created_at).toLocaleTimeString(
                        undefined,
                        {
                          hour: "2-digit",
                          minute: "2-digit",
                        },
                      )}
                    </small>
                  </div>

                  <div className="study-chat-message-bubble">
                    <p>{message.content}</p>
                  </div>

                  {/* Retrieval information */}

                  {message.response && (
                    <details className="study-chat-retrieval">
                      <summary>
                        📖 View answer sources and retrieval details
                      </summary>

                      <div className="study-chat-retrieval-content">
                        <p>
                          <strong>Rewritten query:</strong>{" "}
                          {message.response.rewritten_query}
                        </p>

                        <p>
                          <strong>Grounded:</strong>{" "}
                          {message.response.grounding.grounded
                            ? "Yes"
                            : "No"}
                        </p>

                        <p>
                          <strong>Confidence:</strong>{" "}
                          {(
                            message.response.grounding.confidence * 100
                          ).toFixed(1)}
                          %
                        </p>

                        {message.response.grounding.unsupported_claims
                          .length > 0 && (
                          <>
                            <h4>Unsupported claims</h4>

                            <ul>
                              {message.response.grounding.unsupported_claims.map(
                                (claim, index) => (
                                  <li key={index}>{claim}</li>
                                ),
                              )}
                            </ul>
                          </>
                        )}

                        <h4>Sources</h4>

                        {message.response.sources.length === 0 ? (
                          <p>No sources were returned.</p>
                        ) : (
                          <div className="study-chat-sources">
                            {message.response.sources.map((source) => (
                              <div
                                className="study-chat-source-card"
                                key={source.chunk_id}
                              >
                                <strong>
                                  Source {source.chunk_index + 1}
                                </strong>

                                <span>
                                  Page: {source.page_number}
                                </span>

                                <span>
                                  Score: {source.score.toFixed(3)}
                                </span>

                                <small>
                                  Document ID: {source.document_id}
                                </small>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    </details>
                  )}
                </div>
              </article>
            ))
          )}

          {loading && (
            <div className="study-chat-thinking">
              <span className="thinking-dot"></span>
              <span className="thinking-dot"></span>
              <span className="thinking-dot"></span>
              <span>AI is preparing your answer...</span>
            </div>
          )}

        </section>

        {error && (
          <div className="study-chat-error" role="alert">
            ⚠️ {error}
          </div>
        )}

        {/* Question input */}

        <form
          className="study-chat-composer"
          onSubmit={handleSubmit}
        >
          <div className="study-chat-composer-input">
            <textarea
              id="chat-query"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              maxLength={2000}
              rows={2}
              placeholder="Ask anything about your study materials..."
              required
              disabled={loading || loadingHistory}
            />

            <div className="study-chat-composer-footer">
              <span>{query.length}/2000 characters</span>

              <button
                type="submit"
                disabled={loading || loadingHistory || !query.trim()}
              >
                {loading ? "Thinking..." : "Send question ↑"}
              </button>
            </div>
          </div>

          <p className="study-chat-disclaimer">
            AI-generated answers may need verification. Check the
            retrieved sources when accuracy matters.
          </p>
        </form>

      </section>
    </div>
  );
}

export default Chat;