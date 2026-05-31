"use client";

import React, { createContext, useContext, useEffect, useState } from 'react';
import { useSession } from 'next-auth/react';
import {
  authenticateGoogleUser,
  clearBackendAuthToken,
  createWorkspace,
  getWorkspace,
  saveWorkspace,
  type ProfilePayload,
} from '@/services/api';

type MatchResult = any;

type ProfileContextType = {
  profile: ProfilePayload | null;
  setProfile: (p: ProfilePayload | null) => void;
  matchResult: MatchResult | null;
  setMatchResult: (m: MatchResult | null) => void;
  workspaceId: string | null;
  authReady: boolean;
  workspaceReady: boolean;
};

const ProfileContext = createContext<ProfileContextType | undefined>(undefined);

const STORAGE_KEY = 'adhikar.workspace.id.v1';

export const ProfileProvider: React.FC<React.PropsWithChildren<{}>> = ({ children }) => {
  const { data: session, status } = useSession();
  const [workspaceId, setWorkspaceId] = useState<string | null>(null);
  const [authReady, setAuthReady] = useState(false);
  const [workspaceReady, setWorkspaceReady] = useState(false);
  const [profile, setProfileState] = useState<ProfilePayload | null>(null);
  const [matchResult, setMatchResultState] = useState<MatchResult | null>(null);

  useEffect(() => {
    let mounted = true;

    async function syncAuth() {
      console.info('[auth] session status', status);
      console.info('[auth] session payload', session);
      console.info('[auth] session.idToken', (session as any)?.idToken || null);
      if (status === 'loading') {
        return;
      }

      if (status !== 'authenticated') {
        clearBackendAuthToken();
        if (mounted) {
          setAuthReady(false);
          setWorkspaceReady(false);
        }
        return;
      }

      const idToken = (session as any)?.idToken as string | undefined;
      if (!idToken) {
        console.warn('[auth] session is authenticated but idToken is missing');
        if (mounted) {
          setAuthReady(false);
        }
        return;
      }

      try {
        const authResponse = await authenticateGoogleUser(idToken);
        if (mounted) {
          console.info('[auth] backend auth confirmed', { userId: authResponse.user.id, email: authResponse.user.email });
          setAuthReady(true);
        }
      } catch (error) {
        console.error('Failed to sync backend auth', error);
        if (mounted) {
          setAuthReady(false);
        }
      }
    }

    syncAuth();

    return () => {
      mounted = false;
    };
  }, [session, status]);

  useEffect(() => {
    let mounted = true;

    async function boot() {
      try {
        if (!authReady) {
          console.info('[workspace] bootstrap skipped because authReady is false');
          return;
        }

        console.info('[workspace] bootstrapping authenticated workspace');
        const created = await createWorkspace();
        if (!mounted) {
          return;
        }

        setWorkspaceId(created.workspace_id);
        try {
          window.localStorage.setItem(STORAGE_KEY, created.workspace_id);
        } catch {
          // ignore
        }

        if (created.profile || created.match_result) {
          setProfileState(created.profile ?? null);
          setMatchResultState(created.match_result ?? null);
        } else {
          const workspace = await getWorkspace(created.workspace_id);
          if (!mounted) {
            return;
          }

          setProfileState(workspace.profile ?? null);
          setMatchResultState(workspace.match_result ?? null);
        }
      } catch (error) {
        console.error('Failed to load workspace', error);
      } finally {
        if (mounted) {
          setWorkspaceReady(true);
        }
      }
    }

    boot();

    return () => {
      mounted = false;
    };
  }, [authReady]);

  useEffect(() => {
    if (!workspaceId || !workspaceReady) {
      return;
    }

    const timeout = window.setTimeout(() => {
      console.info('[workspace] persisting workspace state', { workspaceId });
      saveWorkspace(workspaceId, { profile, match_result: matchResult }).catch((error) => {
        console.error('Failed to persist workspace', error);
      });
    }, 250);

    return () => window.clearTimeout(timeout);
  }, [workspaceId, workspaceReady, profile, matchResult]);

  const setProfile = (p: ProfilePayload | null) => setProfileState(p);
  const setMatchResult = (m: MatchResult | null) => setMatchResultState(m);

  return (
    <ProfileContext.Provider value={{ profile, setProfile, matchResult, setMatchResult, workspaceId, authReady, workspaceReady }}>
      {children}
    </ProfileContext.Provider>
  );
};

export function useProfile() {
  const ctx = useContext(ProfileContext);
  if (!ctx) throw new Error('useProfile must be used within ProfileProvider');
  return ctx;
}
