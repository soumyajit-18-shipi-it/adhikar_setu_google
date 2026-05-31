import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

const cwd = process.cwd();
const loadedEnvFile = [
  path.join(cwd, '.env.local'),
  path.join(cwd, '.env'),
  path.resolve(cwd, '..', '.env.local'),
  path.resolve(cwd, '..', '.env'),
].find((candidate) => fs.existsSync(candidate)) || null;

export async function GET() {
  const payload = {
    hasClientId: Boolean(process.env.GOOGLE_CLIENT_ID),
    clientIdPrefix: process.env.GOOGLE_CLIENT_ID ? `${process.env.GOOGLE_CLIENT_ID.slice(0, 15)}...` : null,
    secretLength: process.env.GOOGLE_CLIENT_SECRET ? process.env.GOOGLE_CLIENT_SECRET.length : 0,
    nextAuthUrl: process.env.NEXTAUTH_URL || null,
    nodeEnv: process.env.NODE_ENV || null,
    cwd,
    loadedEnvFile,
  };

  console.info('[auth/env-check]', payload);

  return NextResponse.json(payload);
}
