import { useCallback, useEffect, useState } from "react";
import {
  deleteDocument,
  getDocuments,
  retryDocument,
  uploadDocument,
} from "../api/documents";
import type { DocumentResponse } from "../types/documents";

interface DocumentsProps {
  onBack: () => void;
}

const MAX_FILE_SIZE = 20 * 1024 * 1024;

const ALLOWED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "application/vnd.openxmlformats-officedocument.presentationml.presentation",
  "text/plain",
];

function formatFileSize(bytes: number): string {
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function Documents({ onBack }: DocumentsProps) {
  const [documents, setDocuments] = useState<DocumentResponse[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [subject, setSubject] = useState("");
  const [chapter, setChapter] = useState("");
  const [author, setAuthor] = useState("");
  const [tags, setTags] = useState("");

  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadDocuments = useCallback(async () => {
    try {
      setError("");
      const result = await getDocuments();
      setDocuments(result);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not load documents.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadDocuments();
  }, [loadDocuments]);

  async function handleUpload() {
    setError("");
    setNotice("");

    if (!file) {
      setError("Please select a file.");
      return;
    }

    if (!ALLOWED_TYPES.includes(file.type)) {
      setError("Only PDF, DOCX, PPTX and TXT files are supported.");
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      setError("The file must not exceed 20 MB.");
      return;
    }

    setUploading(true);

    try {
      const response = await uploadDocument(file, {
        subject: subject.trim(),
        chapter: chapter.trim(),
        author: author.trim(),
        tags: tags.trim(),
      });

      setNotice(response.message);
      setFile(null);
      setSubject("");
      setChapter("");
      setAuthor("");
      setTags("");

      const input = document.getElementById(
        "document-file",
      ) as HTMLInputElement | null;

      if (input) {
        input.value = "";
      }

      await loadDocuments();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Upload failed.",
      );
    } finally {
      setUploading(false);
    }
  }

  async function handleRetry(documentId: string) {
    setError("");
    setNotice("");

    try {
      const result = await retryDocument(documentId);
      setNotice(`Document queued for retry. Job ID: ${result.job_id}`);
      await loadDocuments();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Retry failed.",
      );
    }
  }

  async function handleDelete(doc: DocumentResponse) {
    const confirmed = window.confirm(
      `Delete "${doc.original_filename}"?`,
    );

    if (!confirmed) {
      return;
    }

    setError("");
    setNotice("");

    try {
      await deleteDocument(doc.id);
      setNotice("Document deleted.");
      await loadDocuments();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Delete failed.",
      );
    }
  }

  function getStatusClass(status: string) {
    switch (status) {
      case "indexed":
        return "success";
      case "processing":
        return "processing";
      case "failed":
        return "failed";
      default:
        return "uploaded";
    }
  }

  return (
    <div className="documents-page">
      <button
        type="button"
        className="documents-back-button"
        onClick={onBack}
      >
        ← Back to dashboard
      </button>

      <section className="documents-heading">
        <div>
          <p className="documents-eyebrow">YOUR LIBRARY</p>
          <h1>My Documents</h1>
          <p>
            Upload, organize, and manage your study materials in one place.
          </p>
        </div>

        <div className="documents-heading-icon">📚</div>
      </section>

      {error && (
        <div className="documents-alert error" role="alert">
          <span>⚠️</span>
          {error}
        </div>
      )}

      {notice && (
        <div className="documents-alert success" role="status">
          <span>✓</span>
          {notice}
        </div>
      )}

      <section className="upload-card">
        <div className="documents-section-heading">
          <div className="documents-section-icon">⬆️</div>
          <div>
            <h2>Upload a document</h2>
            <p>Add study materials to your personal library.</p>
          </div>
        </div>

        <div className="file-upload-area">
          <div className="upload-symbol">📄</div>

          <h3>{file ? file.name : "Choose a study document"}</h3>

          <p>
            PDF, DOCX, PPTX or TXT · Maximum file size: 20 MB
          </p>

          <label htmlFor="document-file" className="file-select-button">
            Choose file
          </label>

          <input
            id="document-file"
            className="documents-file-input"
            type="file"
            accept=".pdf,.docx,.pptx,.txt"
            onChange={(event) =>
              setFile(event.target.files?.[0] ?? null)
            }
          />

          <span className="selected-file-name">
            {file
              ? `Selected: ${file.name} (${formatFileSize(file.size)})`
              : "No file selected"}
          </span>
        </div>

        <div className="documents-form">
          <div className="documents-form-heading">
            <h3>Document details</h3>
            <span>Optional information</span>
          </div>

          <div className="documents-form-grid">
            <div className="documents-field">
              <label htmlFor="subject">Subject</label>
              <input
                id="subject"
                value={subject}
                onChange={(event) => setSubject(event.target.value)}
                placeholder="e.g. Biology"
              />
            </div>

            <div className="documents-field">
              <label htmlFor="chapter">Chapter</label>
              <input
                id="chapter"
                value={chapter}
                onChange={(event) => setChapter(event.target.value)}
                placeholder="e.g. Cell Biology"
              />
            </div>

            <div className="documents-field">
              <label htmlFor="author">Author</label>
              <input
                id="author"
                value={author}
                onChange={(event) => setAuthor(event.target.value)}
                placeholder="e.g. John Smith"
              />
            </div>

            <div className="documents-field">
              <label htmlFor="tags">Tags</label>
              <input
                id="tags"
                value={tags}
                onChange={(event) => setTags(event.target.value)}
                placeholder="biology, chapter 1, exam"
              />
              <small>Separate multiple tags with commas.</small>
            </div>
          </div>

          <button
            type="button"
            className="documents-upload-button"
            onClick={handleUpload}
            disabled={uploading}
          >
            {uploading ? "Uploading..." : "⬆ Upload document"}
          </button>
        </div>
      </section>

      <section className="uploaded-documents-section">
        <div className="uploaded-documents-heading">
          <div>
            <p className="documents-eyebrow">YOUR COLLECTION</p>
            <h2>Uploaded documents</h2>
            <p>Manage the materials you've added to your library.</p>
          </div>

          <button
            type="button"
            className="documents-refresh-button"
            onClick={() => void loadDocuments()}
          >
            ↻ Refresh
          </button>
        </div>

        {loading ? (
          <div className="documents-empty-state">
            <div className="empty-state-icon">⏳</div>
            <h3>Loading documents...</h3>
            <p>Please wait while we fetch your library.</p>
          </div>
        ) : documents.length === 0 ? (
          <div className="documents-empty-state">
            <div className="empty-state-icon">📂</div>
            <h3>No documents yet</h3>
            <p>Upload your first study document to get started.</p>
          </div>
        ) : (
          <div className="documents-grid">
            {documents.map((doc) => (
              <article className="document-card" key={doc.id}>
                <div className="document-card-top">
                  <div className="document-file-icon">📄</div>

                  <span
                    className={`document-status ${getStatusClass(doc.status)}`}
                  >
                    {doc.status}
                  </span>
                </div>

                <h3 title={doc.original_filename}>
                  {doc.original_filename}
                </h3>

                <p className="document-size">
                  {formatFileSize(doc.file_size)}
                </p>

                <div className="document-metadata">
                  {doc.subject && (
                    <p><strong>Subject:</strong> {doc.subject}</p>
                  )}

                  {doc.chapter && (
                    <p><strong>Chapter:</strong> {doc.chapter}</p>
                  )}

                  {doc.author && (
                    <p><strong>Author:</strong> {doc.author}</p>
                  )}

                  {doc.tags && doc.tags.length > 0 && (
                    <p><strong>Tags:</strong> {doc.tags.join(", ")}</p>
                  )}
                </div>

                {doc.processing_error && (
                  <div className="document-processing-error" role="alert">
                    {doc.processing_error}
                  </div>
                )}

                <div className="document-card-actions">
                  {doc.status === "failed" && (
                    <button
                      type="button"
                      className="document-retry-button"
                      onClick={() => void handleRetry(doc.id)}
                    >
                      ↻ Retry
                    </button>
                  )}

                  <button
                    type="button"
                    className="document-delete-button"
                    onClick={() => void handleDelete(doc)}
                  >
                    Delete
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default Documents;