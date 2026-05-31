import axios from 'axios';
import { SECTORS, TELANGANA_DISTRICTS } from '@/lib/mock-data';

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  process.env.NEXT_PUBLIC_API_BASE_URL ||
  (process.env.NODE_ENV === 'production'
    ? 'https://civictech-hackathon.onrender.com'
    : 'http://localhost:8000');

const client = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

const AUTH_TOKEN_KEY = 'adhikar.backend.token.v1';

client.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    try {
      const token = window.localStorage.getItem(AUTH_TOKEN_KEY);
      if (token) {
        config.headers = config.headers ?? {};
        config.headers.Authorization = `Bearer ${token}`;
      }
    } catch {
      // ignore
    }
  }
  return config;
});

export type WorkspaceRecord = {
  workspace_id: string;
  profile: ProfilePayload | null;
  match_result: any | null;
  created_at: string;
  updated_at: string;
};

export type BackendUser = {
  id: string;
  googleId: string;
  name: string;
  email: string;
  profileImage?: string | null;
  role: string;
  createdAt: string;
  updatedAt: string;
  lastLogin?: string | null;
};

export type AuthResponse = {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: BackendUser;
};

export interface ProfilePayload {
  business_name: string;
  sector: string;
  annual_turnover: number;
  employees: number;
  gst_registered: boolean;
  exporter: boolean;
  women_owned: boolean;
  district: string;
}

export async function authenticateGoogleUser(idToken: string): Promise<AuthResponse> {
  console.info('[auth] exchanging Google token with backend');
  const res = await client.post('/api/auth/google', { id_token: idToken });
  if (typeof window !== 'undefined') {
    window.localStorage.setItem(AUTH_TOKEN_KEY, res.data.access_token);
  }
  console.info('[auth] backend JWT stored', { userId: res.data.user?.id, email: res.data.user?.email });
  return res.data;
}

export function clearBackendAuthToken() {
  if (typeof window === 'undefined') return;
  window.localStorage.removeItem(AUTH_TOKEN_KEY);
  console.info('[auth] backend JWT cleared');
}

export async function createWorkspace(): Promise<WorkspaceRecord> {
  const res = await client.post('/api/workspaces');
  return res.data;
}

export async function getWorkspace(workspaceId: string): Promise<WorkspaceRecord> {
  const res = await client.get(`/api/workspaces/${encodeURIComponent(workspaceId)}`);
  return res.data;
}

export async function saveWorkspace(workspaceId: string, payload: { profile?: ProfilePayload | null; match_result?: any | null }): Promise<WorkspaceRecord> {
  const res = await client.put(`/api/workspaces/${encodeURIComponent(workspaceId)}`, payload);
  return res.data;
}

export async function downloadReport(path: string): Promise<Blob> {
  const res = await client.get(path, { responseType: 'blob' });
  return res.data;
}

export async function saveReportDownload(path: string, filename: string): Promise<void> {
  const blob = await downloadReport(path);
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

export async function getSectors(): Promise<string[]> {
  try {
    const res = await client.get('/api/meta/sectors');
    const sectors = res.data.sectors || [];
    return sectors.length > 0 ? sectors : SECTORS;
  } catch (error) {
    console.warn('[meta] falling back to local sectors', error);
    return SECTORS;
  }
}

export async function getDistricts(): Promise<string[]> {
  try {
    const res = await client.get('/api/meta/districts');
    const districts = res.data.districts || [];
    return districts.length > 0 ? districts : TELANGANA_DISTRICTS;
  } catch (error) {
    console.warn('[meta] falling back to local districts', error);
    return TELANGANA_DISTRICTS;
  }
}

export async function matchSchemes(payload: ProfilePayload): Promise<any> {
  const res = await client.post('/api/schemes/match', payload);
  return res.data;
}

export async function calculateLoss(payload: ProfilePayload): Promise<any> {
  const res = await client.post('/api/loss/calculate', payload);
  return res.data;
}

export async function uploadRejection(file: File): Promise<any> {
  const form = new FormData();
  form.append('file', file);
  const res = await client.post('/api/rejection/explain', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: () => {},
  });
  return res.data;
}

export async function getAnalytics(): Promise<any> {
  const res = await client.get('/api/analytics/exclusion');
  return res.data;
}

export default client;
