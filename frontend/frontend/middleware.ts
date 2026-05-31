import { withAuth } from 'next-auth/middleware';

export default withAuth({
  callbacks: {
    authorized({ token, req }) {
      const decision = Boolean(token);
      console.info('[middleware] auth decision', {
        path: req.nextUrl.pathname,
        decision: decision ? 'allow' : 'redirect',
        hasToken: Boolean(token),
      });
      return decision;
    },
  },
  pages: {
    signIn: '/auth/signin',
  },
});

export const config = {
  matcher: ['/dashboard/:path*', '/calculator/:path*', '/rejection/:path*', '/policymaker/:path*', '/profile/:path*'],
};
