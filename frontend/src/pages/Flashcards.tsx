import { useEffect, useState } from "react";
import { getDocuments } from "../api/documents";
import { generateFlashcards } from "../api/study";
import type { DocumentResponse } from "../types/documents";
import type { Flashcard } from "../types/chat";

interface FlashcardsProps {
  onBack: () => void;
}

function Flashcards({ onBack }: FlashcardsProps) {
  const [documents, setDocuments] = useState<DocumentResponse[]>([]);
  const [documentId, setDocumentId] = useState("");
  const [count, setCount] = useState(10);
  const [flashcards, setFlashcards] = useState<Flashcard[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [showAnswer, setShowAnswer] = useState(false);

  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadDocuments() {
      try {
        const data = await getDocuments();
        setDocuments(
          data.filter((document) => document.status === "indexed"),
        );
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Unable to load documents.",
        );
      } finally {
        setLoadingDocuments(false);
      }
    }

    loadDocuments();
  }, []);

  async function handleGenerate() {
    if (!documentId) {
      setError("Please select a document.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setFlashcards([]);
      setCurrentIndex(0);
      setShowAnswer(false);

      const response = await generateFlashcards({
        document_id: documentId,
        count,
      });

      setFlashcards(response.flashcards);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to generate flashcards.",
      );
    } finally {
      setLoading(false);
    }
  }

  function handleNext() {
    setCurrentIndex((previous) => previous + 1);
    setShowAnswer(false);
  }

  function handlePrevious() {
    setCurrentIndex((previous) => previous - 1);
    setShowAnswer(false);
  }

  const currentCard = flashcards[currentIndex];
  const progress = flashcards.length
    ? ((currentIndex + 1) / flashcards.length) * 100
    : 0;

  return (
    <div className="flashcards-page">
      <header className="flashcards-header">
        <div className="flashcards-brand">
          <div className="brand-icon">S</div>
          <div>
            <h2>Smart Study</h2>
            <span>Assistant</span>
          </div>
        </div>

        <button
          type="button"
          className="flashcards-back-button"
          onClick={onBack}
        >
          ← Back to Dashboard
        </button>
      </header>

      <main className="flashcards-content">
        <section className="flashcards-intro">
          <p className="section-eyebrow">ACTIVE RECALL</p>
          <h1>AI Flashcards</h1>
          <p>
            Turn your study materials into flashcards and strengthen your
            memory one question at a time.
          </p>
        </section>

        <section className="flashcards-generator">
          <div className="flashcards-section-heading">
            <div>
              <h2>Create your flashcards</h2>
              <p>Choose a document and customize your practice session.</p>
            </div>
            <span className="flashcards-heading-icon">✦</span>
          </div>

          <div className="flashcards-form">
            <div className="flashcards-field">
              <label htmlFor="flashcard-document">Study document</label>

              {loadingDocuments ? (
                <p className="flashcards-muted">Loading documents...</p>
              ) : (
                <select
                  id="flashcard-document"
                  value={documentId}
                  onChange={(event) => setDocumentId(event.target.value)}
                >
                  <option value="">Choose an indexed document</option>
                  {documents.map((document) => (
                    <option key={document.id} value={document.id}>
                      {document.original_filename}
                    </option>
                  ))}
                </select>
              )}
            </div>

            <div className="flashcards-field">
              <label htmlFor="flashcard-count">Number of cards</label>
              <input
                id="flashcard-count"
                type="number"
                min="1"
                max="50"
                value={count}
                onChange={(event) => {
                  const value = Number(event.target.value);
                  setCount(value);
                }}
              />
              <span className="flashcards-field-hint">
                Choose between 1 and 50 cards.
              </span>
            </div>

            <button
              type="button"
              className="flashcards-generate-button"
              onClick={handleGenerate}
              disabled={
                loading ||
                loadingDocuments ||
                !documentId ||
                count < 1 ||
                count > 50
              }
            >
              {loading ? "Generating your cards..." : "✦ Generate Flashcards"}
            </button>
          </div>

          {error && (
            <p className="flashcards-error" role="alert">
              {error}
            </p>
          )}

          {!loadingDocuments && documents.length === 0 && (
            <div className="flashcards-empty-documents">
              <span>📚</span>
              <p>No indexed documents found.</p>
              <small>Upload and process a document before generating flashcards.</small>
            </div>
          )}
        </section>

        {loading && (
          <div className="flashcards-loading">
            <div className="flashcards-spinner" />
            <h3>Creating your study cards...</h3>
            <p>AI is preparing questions from your document.</p>
          </div>
        )}

        {flashcards.length > 0 && currentCard && (
          <section className="flashcard-study-section">
            <div className="flashcard-study-heading">
              <div>
                <p className="section-eyebrow">YOUR STUDY SESSION</p>
                <h2>Let's practice!</h2>
              </div>
              <span className="flashcard-count-badge">
                {currentIndex + 1} / {flashcards.length}
              </span>
            </div>

            <div className="flashcard-progress-info">
              <span>Study progress</span>
              <span>{Math.round(progress)}%</span>
            </div>

            <div className="flashcard-progress">
              <div
                className="flashcard-progress-fill"
                style={{ width: `${progress}%` }}
              />
            </div>

            <div className={`flashcard-card ${showAnswer ? "answer-mode" : ""}`}>
              <div className="flashcard-card-top">
                <span className="flashcard-label">
                  {showAnswer ? "✦ ANSWER" : "✦ QUESTION"}
                </span>
                <span className="flashcard-card-number">
                  CARD {currentIndex + 1}
                </span>
              </div>

              <div className="flashcard-card-content">
                <h2>
                  {showAnswer ? currentCard.answer : currentCard.question}
                </h2>
              </div>

              <div className="flashcard-card-bottom">
                <span>
                  {showAnswer
                    ? "Take a moment to understand the answer."
                    : "Try to answer before revealing the solution."}
                </span>
              </div>
            </div>

            <button
              type="button"
              className="flashcard-reveal-button"
              onClick={() => setShowAnswer((previous) => !previous)}
            >
              {showAnswer ? "↑ Show Question" : "↓ Reveal Answer"}
            </button>

            <div className="flashcard-navigation">
              <button
                type="button"
                className="flashcard-previous-button"
                onClick={handlePrevious}
                disabled={currentIndex === 0}
              >
                ← Previous
              </button>

              {currentIndex < flashcards.length - 1 ? (
                <button
                  type="button"
                  className="flashcard-next-button"
                  onClick={handleNext}
                >
                  Next Card →
                </button>
              ) : (
                <button
                  type="button"
                  className="flashcard-next-button"
                  onClick={() => {
                    setCurrentIndex(0);
                    setShowAnswer(false);
                  }}
                >
                  ↻ Restart Session
                </button>
              )}
            </div>

            {currentIndex === flashcards.length - 1 && (
              <div className="flashcard-complete">
                <span>🎉</span>
                <div>
                  <strong>You've reached the last flashcard!</strong>
                  <p>Great work. Restart the session to practice again.</p>
                </div>
              </div>
            )}
          </section>
        )}

        {flashcards.length === 0 && !loading && (
          <div className="flashcards-start-message">
            <span>🧠</span>
            <h3>Ready to test your memory?</h3>
            <p>
              Generate your flashcards above to begin your active recall
              practice session.
            </p>
          </div>
        )}

        <footer className="dashboard-footer">
          Smart Study Assistant · Learn smarter, every day.
        </footer>
      </main>
    </div>
  );
}

export default Flashcards;