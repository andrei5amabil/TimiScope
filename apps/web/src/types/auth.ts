export interface User {
  id: string;
  email: string;
  username: string;
  role: "personal" | "business" | "admin";
  is_active: boolean;
  email_verified_at: string | null;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterPayload {
  email: string;
  username: string;
  password: string;
}