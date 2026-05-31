import { NextRequest, NextResponse } from 'next/server';
import { getToken } from 'next-auth/jwt';

const BACKEND_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  process.env.NEXT_PUBLIC_API_BASE_URL ||
  'http://localhost:8000';

const cwd = process.cwd();
const loadedEnvFile = `${cwd}\\.env.local`;

export async function GET(request: NextRequest) {
  const nextAuthToken = await getToken({ req: request, secret: process.env.NEXTAUTH_SECRET });
  const authorization = request.headers.get('authorization') || '';
  const backendResponse = authorization
    ? await fetch(`${BACKEND_BASE_URL}/api/auth/me`, {
        headers: {
          authorization,
        },
      })
    : null;

  const backendUser = backendResponse?.ok ? await backendResponse.json() : null;

  const payload = {
    sessionStatus: nextAuthToken ? 'authenticated' : 'unauthenticated',
    sessionUser: nextAuthToken?.email || nextAuthToken?.name || null,
    jwtStatus: authorization ? (backendResponse?.ok ? 'valid' : 'invalid') : 'missing',
    userStatus: backendUser?.user || null,
    cwd,
    loadedEnvFile,
    hasClientId: Boolean(process.env.GOOGLE_CLIENT_ID),
    clientIdPrefix: process.env.GOOGLE_CLIENT_ID ? `${process.env.GOOGLE_CLIENT_ID.slice(0, 15)}...` : null,
    secretLength: process.env.GOOGLE_CLIENT_SECRET ? process.env.GOOGLE_CLIENT_SECRET.length : 0,
    nextAuthUrl: process.env.NEXTAUTH_URL || null,
    nodeEnv: process.env.NODE_ENV || null,
  };

  console.info('[auth/debug]', payload);

  return NextResponse.json(payload, {
    status: 200,
  });
}