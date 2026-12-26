import { useEffect, useState } from "react";
import {
  generateRevisionNotes,
  generateSummary,
} from "../api/study";
import { getDocuments } from "../api/documents";
import type { DocumentResponse } from "../types/documents";

interface StudyToolsProps {
  onBack: () => void;
}

type ToolType = "summary" | "notes";

function StudyTools({ onBack }: StudyToolsProps) {
  const [documents, setDocuments] = useState<DocumentResponse[]>([]);
  const [documentId, setDocumentId] = useState("");
  const [tool, setTool] = useState<ToolType>("summary");
  const [result, setResult] = useState("");
  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    getDocuments()
      .then((items) => {
        setDocuments(items.filter((doc) => doc.status === "indexed"));
      })
      .catch((err: unknown) => {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load documents.",
        );
      })
      .finally(() => setLoadingDocuments(false));
  }, []);

  async function handleGenerate() {
    if (!documentId) {
      setError("Please select an indexed document.");
      return;
    }

    setGenerating(true);
    setError("");
    setResult("");
    setCopied(false);

    try {
      if (tool === "summary") {
        const response = await generateSummary({
          document_id: documentId,
        });

        setResult(response.summary);
      } else {
        const response = await generateRevisionNotes({
          document_id: documentId,
        });

        setResult(response.notes);
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Study content generation failed.",
      );
    } finally {
      setGenerating(false);
    }
  }

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(result);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      setError("Unable to copy the result. Please try again.");
    }
  }

  return (
    <div className="study-tools-page">

      <button
        type="button"
        className="study-tools-back"
        onClick={onBack}
      >
        ← Back to dashboard
      </button>

      {/* Page heading */}

      <section className="study-tools-heading">
        <div>
          <p className="study-tools-eyebrow">SMART LEARNING TOOLS</p>
          <h1>Summary & Revision Notes</h1>
          <p>
            Turn your study materials into easy-to-understand summaries
            and effective revision notes.
          </p>
        </div>

        <div className="study-tools-heading-icon">📝</div>
      </section>

      {error && (
        <div className="study-tools-alert" role="alert">
          ⚠️ {error}
        </div>
      )}

      {/* Generator workspace */}

      <section className="study-tools-workspace">

        <div className="study-tools-workspace-heading">
          <div className="study-tools-icon">✨</div>

          <div>
            <h2>AI Study Content Generator</h2>
            <p>Choose your document and the content you want to create.</p>
          </div>
        </div>

        {/* Document selection */}

        <div className="study-tools-document-selector">
          <label htmlFor="study-document">
            Select your study document
          </label>

          <select
            id="study-document"
            value={documentId}
            onChange={(event) => {
              setDocumentId(event.target.value);
              setResult("");
              setError("");
            }}
            disabled={loadingDocuments || generating}
          >
            <option value="">Choose a document</option>

            {documents.map((doc) => (
              <option key={doc.id} value={doc.id}>
                {doc.original_filename}
              </option>
            ))}
          </select>

          {loadingDocuments && (
            <small>Loading your documents...</small>
          )}

          {!loadingDocuments && documents.length === 0 && (
            <div className="study-tools-no-documents">
              <span>📂</span>
              <p>No indexed documents available.</p>
              <small>
                Upload a document and wait for processing to finish
                before generating study content.
              </small>
            </div>
          )}
        </div>

        {/* Tool selection */}

        <div className="study-tools-choice-heading">
          <h3>What would you like to generate?</h3>
          <p>Select one of the study tools below.</p>
        </div>

        <div className="study-tools-options">

          <button
            type="button"
            className={`study-tool-option ${
              tool === "summary" ? "active" : ""
            }`}
            onClick={() => {
              setTool("summary");
              setResult("");
              setError("");
              setCopied(false);
            }}
            disabled={generating}
          >
            <div className="study-tool-option-icon summary-icon">
              📄
            </div>

            <div className="study-tool-option-text">
              <strong>Generate Summary</strong>
              <span>
                Get a concise explanation of the important concepts
                in your document.
              </span>
            </div>

            <span className="study-tool-radio">
              {tool === "summary" ? "✓" : ""}
            </span>
          </button>

          <button
            type="button"
            className={`study-tool-option ${
              tool === "notes" ? "active" : ""
            }`}
            onClick={() => {
              setTool("notes");
              setResult("");
              setError("");
              setCopied(false);
            }}
            disabled={generating}
          >
            <div className="study-tool-option-icon notes-icon">
              📚
            </div>

            <div className="study-tool-option-text">
              <strong>Generate Revision Notes</strong>
              <span>
                Create organized notes to help you revise important
                topics before exams.
              </span>
            </div>

            <span className="study-tool-radio">
              {tool === "notes" ? "✓" : ""}
            </span>
          </button>

        </div>

        {/* Generate button */}

        <button
          type="button"
          className="study-tools-generate-button"
          onClick={handleGenerate}
          disabled={
            generating ||
            loadingDocuments ||
            documents.length === 0
          }
        >
          {generating
            ? "Generating your content..."
            : tool === "summary"
              ? "✨ Generate Summary"
              : "✨ Generate Revision Notes"}
        </button>

        <p className="study-tools-hint">
          AI will analyze your selected document to generate the content.
        </p>

      </section>

      {/* Loading state */}

      {generating && (
        <section className="study-tools-loading">
          <div className="study-tools-loader"></div>
          <h3>Creating your study content</h3>
          <p>
            Please wait while AI analyzes your document.
          </p>
        </section>
      )}

      {/* Generated result */}

      {result && !generating && (
        <section className="study-tools-result">

          <div className="study-tools-result-header">
            <div>
              <p className="study-tools-eyebrow">GENERATED CONTENT</p>

              <h2>
                {tool === "summary"
                  ? "Your Document Summary"
                  : "Your Revision Notes"}
              </h2>

              <p>
                Your study content is ready. Review and copy it
                whenever you need it.
              </p>
            </div>

            <div className="study-tools-result-icon">
              {tool === "summary" ? "📄" : "📚"}
            </div>
          </div>

          <div className="study-tools-result-content">
            {result}
          </div>

          <div className="study-tools-result-footer">
            <span>✓ Content generated successfully</span>

            <button
              type="button"
              onClick={() => void handleCopy()}
              className="study-tools-copy-button"
            >
              {copied ? "✓ Copied!" : "📋 Copy content"}
            </button>
          </div>

        </section>
      )}

    </div>
  );
}

export default StudyTools;