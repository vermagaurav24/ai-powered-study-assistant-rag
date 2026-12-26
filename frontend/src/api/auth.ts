import { apiRequest } from "./client";
import type {
  ApiResponse,
  CurrentUserResponse,
  EmailExistsResponse,
  LoginRequest,
  TokenResponse,
  UserCreate,
  UserResponse,
} from "../types/auth";

export async function registerUser(
  data: UserCreate,
): Promise<ApiResponse<UserResponse>> {
  return apiRequest<ApiResponse<UserResponse>>("/auth/register", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function loginUser(
  data: LoginRequest,
): Promise<TokenResponse> {
  const response = await apiRequest<TokenResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(data),
  });

  localStorage.setItem("access_token", response.access_token);

  return response;
}

export async function getCurrentUser(): Promise<CurrentUserResponse> {
  return apiRequest<CurrentUserResponse>("/users/me");
}

export async function checkEmailExists(
  email: string,
): Promise<ApiResponse<EmailExistsResponse>> {
  return apiRequest<ApiResponse<EmailExistsResponse>>(
    `/users/exists/${encodeURIComponent(email)}`,
  );
}

export function logoutUser(): void {
  localStorage.removeItem("access_token");
}

export function isAuthenticated(): boolean {
  return Boolean(localStorage.getItem("access_token"));
}