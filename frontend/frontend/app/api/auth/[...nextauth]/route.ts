import NextAuth from 'next-auth';
import GoogleProvider from 'next-auth/providers/google';
import fs from 'fs';
import path from 'path';

const cwd = process.cwd();
const envCandidates = [
  path.join(cwd, '.env.local'),
  path.join(cwd, '.env'),
  path.resolve(cwd, '..', '.env.local'),
  path.resolve(cwd, '..', '.env'),
];
const loadedEnvFile = envCandidates.find((candidate) => fs.existsSync(candidate)) || null;

const envDebug = {
  cwd,
  loadedEnvFile,
  googleClientId: Boolean(process.env.GOOGLE_CLIENT_ID),
  googleClientSecret: Boolean(process.env.GOOGLE_CLIENT_SECRET),
  nextAuthSecret: Boolean(process.env.NEXTAUTH_SECRET),
  nextAuthUrl: Boolean(process.env.NEXTAUTH_URL),
  googleClientIdPrefix: process.env.GOOGLE_CLIENT_ID ? `${process.env.GOOGLE_CLIENT_ID.slice(0, 15)}...` : null,
  googleClientSecretLength: process.env.GOOGLE_CLIENT_SECRET ? process.env.GOOGLE_CLIENT_SECRET.length : 0,
  nextAuthUrlValue: process.env.NEXTAUTH_URL || null,
};

console.info('[nextauth] env loaded', envDebug);

const authOptions = {
  providers: [
    (() => {
      const providerConfig = {
        clientId: process.env.GOOGLE_CLIENT_ID ?? '',
        clientSecretLength: process.env.GOOGLE_CLIENT_SECRET ? process.env.GOOGLE_CLIENT_SECRET.length : 0,
      };
      console.info('[nextauth] google provider config', providerConfig);
      return GoogleProvider({
        clientId: process.env.GOOGLE_CLIENT_ID ?? '',
        clientSecret: process.env.GOOGLE_CLIENT_SECRET ?? '',
      profile(profile) {
        const mappedProfile = {
          id: profile.sub,
          name: profile.name,
          email: profile.email,
          image: profile.picture,
        };

        console.info('[nextauth] google profile mapping', {
          profileSub: profile.sub ?? null,
          profileEmail: profile.email ?? null,
          mappedId: mappedProfile.id ?? null,
        });

        return mappedProfile;
      },
      });
    })(),
  ],
  session: {
    strategy: 'jwt' as const,
  },
  callbacks: {
    async jwt({ token, account, profile }: any) {
      console.info('[nextauth] jwt callback input', {
        hasAccount: Boolean(account),
        accountIdToken: account?.id_token ? 'present' : 'missing',
        priorTokenIdToken: token.idToken ? 'present' : 'missing',
        googleId: profile?.sub || token.googleId || null,
      });
      if (account) {
        console.info('[nextauth] jwt account details', {
          provider: account.provider ?? null,
          type: account.type ?? null,
          hasIdToken: Boolean(account.id_token),
          accessToken: account.access_token ? 'present' : 'missing',
          refreshToken: account.refresh_token ? 'present' : 'missing',
        });
      }
      if (account?.id_token) {
        token.idToken = account.id_token;
      }
      if (profile?.sub) {
        token.googleId = profile.sub;
      }
      console.info('[nextauth] jwt callback output', {
        tokenIdToken: token.idToken ? 'present' : 'missing',
        tokenGoogleId: token.googleId || null,
      });
      return token;
    },
    async session({ session, token }: any) {
      console.info('[nextauth] session callback input', {
        tokenIdToken: token.idToken ? 'present' : 'missing',
        tokenGoogleId: token.googleId || null,
        sessionUserEmail: session.user?.email ?? null,
      });
      if (session.user) {
        (session.user as any).googleId = token.googleId;
      }
      (session as any).idToken = token.idToken;
      console.info('[nextauth] session callback output', {
        tokenIdToken: token.idToken ? 'present' : 'missing',
        sessionIdToken: (session as any).idToken ? 'present' : 'missing',
        sessionGoogleId: (session.user as any)?.googleId || null,
      });
      return session;
    },
  },
  logger: {
    error(code: string, metadata: Error | { [key: string]: unknown; error: Error }) {
      console.error('[nextauth][error]', code, metadata);
    },
    warn(code: string) {
      console.warn('[nextauth][warn]', code);
    },
    debug(code: string, metadata: unknown) {
      console.info('[nextauth][debug]', code, metadata);
    },
  },
  pages: {
    signIn: '/auth/signin',
  },
  secret: process.env.NEXTAUTH_SECRET,
};

const handler = NextAuth(authOptions);

export { handler as GET, handler as POST };
