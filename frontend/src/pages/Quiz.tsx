import { useEffect, useState } from "react";
import { getDocuments } from "../api/documents";
import { generateQuiz } from "../api/study";
import type { DocumentResponse } from "../types/documents";
import type { QuizDifficulty, QuizQuestion } from "../types/chat";

interface QuizProps {
  onBack: () => void;
}

function Quiz({ onBack }: QuizProps) {
  const [documents, setDocuments] = useState<DocumentResponse[]>([]);
  const [documentId, setDocumentId] = useState("");
  const [count, setCount] = useState(5);
  const [difficulty, setDifficulty] = useState<QuizDifficulty>("medium");

  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [submitted, setSubmitted] = useState(false);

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

  async function handleGenerateQuiz() {
    if (!documentId) {
      setError("Please select a document.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setQuestions([]);
      setAnswers({});
      setSubmitted(false);

      const response = await generateQuiz({
        document_id: documentId,
        count,
        difficulty,
      });

      setQuestions(response.questions);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to generate quiz.",
      );
    } finally {
      setLoading(false);
    }
  }

  function handleAnswer(questionIndex: number, answer: string) {
    if (submitted) return;

    setAnswers((previous) => ({
      ...previous,
      [questionIndex]: answer,
    }));
  }

  function handleSubmitQuiz() {
    setSubmitted(true);
  }

  function handleRestart() {
    setAnswers({});
    setSubmitted(false);
  }

  const score = questions.reduce((total, question, index) => {
    return total + (answers[index] === question.correct_answer ? 1 : 0);
  }, 0);

  const answeredCount = Object.keys(answers).length;
  const progress = questions.length
    ? (answeredCount / questions.length) * 100
    : 0;

  const percentage = questions.length
    ? Math.round((score / questions.length) * 100)
    : 0;

  return (
    <div className="quiz-page">
      <header className="quiz-header">
        <div className="quiz-header-inner">
          <div className="quiz-brand">
            <div className="quiz-brand-icon">S</div>
            <span>SmartStudy</span>
          </div>

          <button
            type="button"
            className="quiz-back-button"
            onClick={onBack}
          >
            <span>←</span> Dashboard
          </button>
        </div>
      </header>

      <main className="quiz-content">
        <section className="quiz-intro">
          <div className="quiz-eyebrow">
            <span>✦</span> TEST YOUR KNOWLEDGE
          </div>

          <h1>Practice Quiz</h1>

          <p>
            Challenge yourself with AI-generated questions based on your
            study materials. Learn, practice, and improve.
          </p>
        </section>

        <section className="quiz-generator">
          <div className="quiz-section-heading">
            <div className="quiz-heading-icon">⚙</div>
            <div>
              <h2>Quiz Settings</h2>
              <p>Customize your practice session</p>
            </div>
          </div>

          <div className="quiz-form">
            <div className="quiz-field quiz-document-field">
              <label htmlFor="quiz-document">Study Material</label>

              {loadingDocuments ? (
                <div className="quiz-loading-documents">
                  Loading your documents...
                </div>
              ) : (
                <select
                  id="quiz-document"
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

            <div className="quiz-field">
              <label htmlFor="quiz-count">Number of Questions</label>

              <select
                id="quiz-count"
                value={count}
                onChange={(event) => setCount(Number(event.target.value))}
              >
                {[5, 10, 15, 20].map((number) => (
                  <option key={number} value={number}>
                    {number} Questions
                  </option>
                ))}
              </select>
            </div>

            <div className="quiz-field">
              <label htmlFor="quiz-difficulty">Difficulty Level</label>

              <select
                id="quiz-difficulty"
                value={difficulty}
                onChange={(event) =>
                  setDifficulty(event.target.value as QuizDifficulty)
                }
              >
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </div>
          </div>

          <div className="quiz-generator-footer">
            <div className="quiz-settings-note">
              <span>✦</span>
              Questions generated from your document
            </div>

            <button
              type="button"
              className="quiz-generate-button"
              onClick={handleGenerateQuiz}
              disabled={
                loading ||
                loadingDocuments ||
                !documentId ||
                count < 1 ||
                count > 20
              }
            >
              {loading ? (
                <>
                  <span className="quiz-button-spinner" />
                  Generating...
                </>
              ) : (
                <>
                  Generate Quiz <span>→</span>
                </>
              )}
            </button>
          </div>
        </section>

        {error && (
          <div className="quiz-error" role="alert">
            <span>!</span>
            {error}
          </div>
        )}

        {!loadingDocuments && documents.length === 0 && (
          <div className="quiz-empty-state">
            <div className="quiz-empty-icon">📚</div>
            <h3>No Study Materials Found</h3>
            <p>
              Upload and process a document before generating your first
              practice quiz.
            </p>
          </div>
        )}

        {questions.length > 0 && (
          <section className="quiz-study-section">
            <div className="quiz-study-heading">
              <div>
                <div className="quiz-eyebrow">YOUR PRACTICE SESSION</div>
                <h2>Quiz Questions</h2>
                <p>Choose one answer for every question.</p>
              </div>

              <div className="quiz-question-count">
                {questions.length} Questions
              </div>
            </div>

            <div className="quiz-progress-card">
              <div className="quiz-progress-info">
                <span>
                  {submitted ? "Quiz submitted" : "Your progress"}
                </span>
                <strong>
                  {answeredCount} / {questions.length} answered
                </strong>
              </div>

              <div className="quiz-progress">
                <div
                  className="quiz-progress-fill"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>

            {submitted && (
              <div className="quiz-result">
                <div className="quiz-result-icon">
                  {percentage >= 70 ? "🏆" : percentage >= 40 ? "🎯" : "📖"}
                </div>

                <div className="quiz-result-content">
                  <span className="quiz-result-label">QUIZ COMPLETED</span>
                  <h2>
                    {score} <span>/ {questions.length}</span>
                  </h2>
                  <p className="quiz-result-percentage">
                    {percentage}% Score
                  </p>
                  <p className="quiz-result-message">
                    {score === questions.length
                      ? "Excellent! You answered every question correctly."
                      : score >= questions.length * 0.7
                        ? "Great work! You have a good understanding of this topic."
                        : score >= questions.length * 0.4
                          ? "Good attempt! Review the explanations to improve."
                          : "Keep practicing! Review the material and try again."}
                  </p>
                </div>
              </div>
            )}

            <div className="quiz-questions-list">
              {questions.map((question, index) => {
                const selectedAnswer = answers[index];
                const isCorrect =
                  selectedAnswer === question.correct_answer;

                return (
                  <article className="quiz-question" key={index}>
                    <div className="quiz-question-top">
                      <span className="quiz-question-number">
                        QUESTION {String(index + 1).padStart(2, "0")}
                      </span>

                      {submitted && (
                        <span
                          className={`quiz-answer-status ${
                            isCorrect ? "status-correct" : "status-incorrect"
                          }`}
                        >
                          {isCorrect ? "✓ Correct" : "✕ Incorrect"}
                        </span>
                      )}
                    </div>

                    <h3>{question.question}</h3>

                    <div className="quiz-options">
                      {question.options.map((option, optionIndex) => {
                        const isSelected = selectedAnswer === option;
                        const isCorrectOption =
                          option === question.correct_answer;

                        let optionClass = "";

                        if (submitted && isCorrectOption) {
                          optionClass = "correct-option";
                        } else if (submitted && isSelected) {
                          optionClass = "incorrect-option";
                        } else if (isSelected) {
                          optionClass = "selected-option";
                        }

                        return (
                          <label
                            key={optionIndex}
                            className={`quiz-option ${optionClass}`}
                          >
                            <input
                              type="radio"
                              name={`question-${index}`}
                              value={option}
                              checked={isSelected}
                              disabled={submitted}
                              onChange={() =>
                                handleAnswer(index, option)
                              }
                            />

                            <span className="quiz-option-letter">
                              {String.fromCharCode(65 + optionIndex)}
                            </span>

                            <span className="quiz-option-text">
                              {option}
                            </span>

                            {submitted && isCorrectOption && (
                              <span className="quiz-option-indicator">✓</span>
                            )}

                            {submitted && isSelected && !isCorrectOption && (
                              <span className="quiz-option-indicator">✕</span>
                            )}
                          </label>
                        );
                      })}
                    </div>

                    {submitted && (
                      <div
                        className={`quiz-explanation ${
                          isCorrect
                            ? "explanation-correct"
                            : "explanation-incorrect"
                        }`}
                      >
                        <strong>
                          {isCorrect ? "Well done!" : "Correct answer"}
                        </strong>

                        <p>
                          <b>Answer:</b> {question.correct_answer}
                        </p>

                        <p>
                          <b>Explanation:</b> {question.explanation}
                        </p>
                      </div>
                    )}
                  </article>
                );
              })}
            </div>

            <div className="quiz-action-footer">
              {!submitted ? (
                <>
                  <p>
                    {answeredCount === questions.length
                      ? "You're ready! Submit your answers to see your score."
                      : `Answer ${questions.length - answeredCount} more question(s) to continue.`}
                  </p>

                  <button
                    type="button"
                    className="quiz-submit-button"
                    onClick={handleSubmitQuiz}
                    disabled={answeredCount !== questions.length}
                  >
                    Submit Quiz <span>→</span>
                  </button>
                </>
              ) : (
                <>
                  <p>Want to improve your score? Give it another try.</p>

                  <button
                    type="button"
                    className="quiz-restart-button"
                    onClick={handleRestart}
                  >
                    ↻ Try Again
                  </button>
                </>
              )}
            </div>
          </section>
        )}

        {questions.length === 0 && !loading && (
          <div className="quiz-start-message">
            <div className="quiz-start-icon">✦</div>
            <h3>Ready to test yourself?</h3>
            <p>
              Select your study material and quiz preferences above to
              generate a personalized practice session.
            </p>
          </div>
        )}

        <footer className="dashboard-footer">
          <span>SmartStudy Assistant</span>
          <span>Learn smarter. Achieve more.</span>
        </footer>
      </main>
    </div>
  );
}

export default Quiz;