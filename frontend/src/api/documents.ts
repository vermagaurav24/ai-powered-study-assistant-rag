import { apiRequest } from "./client";
import type {
  ApiResponse,
} from "../types/auth";
import type {
  DocumentResponse,
  DocumentStatusResponse,
  RetryDocumentResponse,
} from "../types/documents";

export interface UploadDocumentMetadata {
  subject?: string;
  chapter?: string;
  author?: string;
  tags?: string;
}

export async function uploadDocument(
  file: File,
  metadata: UploadDocumentMetadata = {},
): Promise<ApiResponse<DocumentResponse>> {
  const formData = new FormData();

  formData.append("file", file);

  if (metadata.subject) {
    formData.append("subject", metadata.subject);
  }

  if (metadata.chapter) {
    formData.append("chapter", metadata.chapter);
  }

  if (metadata.author) {
    formData.append("author", metadata.author);
  }

  if (metadata.tags) {
    formData.append("tags", metadata.tags);
  }

  return apiRequest<ApiResponse<DocumentResponse>>(
    "/documents/upload",
    {
      method: "POST",
      body: formData,
    },
  );
}

export async function getDocuments(): Promise<DocumentResponse[]> {
  return apiRequest<DocumentResponse[]>("/documents");
}

export async function getDocumentStatus(
  documentId: string,
): Promise<DocumentStatusResponse> {
  return apiRequest<DocumentStatusResponse>(
    `/documents/${encodeURIComponent(documentId)}/status`,
  );
}

export async function retryDocument(
  documentId: string,
): Promise<RetryDocumentResponse> {
  return apiRequest<RetryDocumentResponse>(
    `/documents/${encodeURIComponent(documentId)}/retry`,
    {
      method: "POST",
    },
  );
}

export async function deleteDocument(
  documentId: string,
): Promise<void> {
  return apiRequest<void>(
    `/documents/${encodeURIComponent(documentId)}`,
    {
      method: "DELETE",
    },
  );
}