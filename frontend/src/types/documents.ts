export type DocumentStatus =
  | "uploaded"
  | "processing"
  | "indexed"
  | "failed";

export interface DocumentResponse {
  id: string;
  owner_id: string;
  original_filename: string;
  mime_type: string;
  file_size: number;

  subject: string | null;
  chapter: string | null;
  author: string | null;
  tags: string[] | null;

  status: DocumentStatus;
  processing_error: string | null;

  created_at: string;
  updated_at: string;
}

export interface DocumentStatusResponse {
  document_id: string;
  status: DocumentStatus;
  processing_error: string | null;
}

export interface RetryDocumentResponse {
  document_id: string;
  status: string;
  job_id: string;
}