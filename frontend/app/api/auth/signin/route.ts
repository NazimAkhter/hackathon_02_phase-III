import { NextRequest, NextResponse } from 'next/server';

/**
 * Next.js API Route Handler for User Signin
 *
 * NOTE: This route is currently UNUSED in the production signin flow.
 * The AuthProvider component makes direct calls to the FastAPI backend
 * for better cookie handling (see components/auth/AuthProvider.tsx:88-94).
 *
 * This route is maintained for:
 * - Future architecture flexibility
 * - Development/testing scenarios
 * - Potential proxy requirements
 */

const BACKEND_API_URL = process.env.NEXT_PUBLIC_API_URL;

if (!BACKEND_API_URL) {
  throw new Error(
    "NEXT_PUBLIC_API_URL is not configured. Please check frontend/.env.local"
  );
}

/**
 * Handle OPTIONS requests for CORS preflight
 * Returns 204 No Content with appropriate CORS headers
 */
export async function OPTIONS(request: NextRequest) {
  return new NextResponse(null, {
    status: 204,
    headers: {
      'Allow': 'POST, OPTIONS',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    },
  });
}

/**
 * Handle GET requests with helpful error message
 * Returns 405 Method Not Allowed with JSON error response
 */
export async function GET(request: NextRequest) {
  return NextResponse.json(
    { error: 'Method Not Allowed. Use POST to sign in.' },
    {
      status: 405,
      headers: { 'Allow': 'POST, OPTIONS' }
    }
  );
}

/**
 * Handle POST requests - main signin endpoint
 * Forwards authentication to FastAPI backend
 */
export async function POST(request: NextRequest) {
  try {
    // Parse request body
    const body = await request.json();
    const { email, password } = body;

    // Forward request to FastAPI backend
    const backendResponse = await fetch(`${BACKEND_API_URL}/api/auth/signin`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    const data = await backendResponse.json();

    // If backend returns error, forward it to frontend
    if (!backendResponse.ok) {
      return NextResponse.json(
        { error: data.detail || data.error || 'Signin failed' },
        { status: backendResponse.status }
      );
    }

    // Extract token from backend response
    const token = data.token;

    if (!token) {
      console.error('[AUTH] No token in backend response');
      return NextResponse.json(
        { error: 'Authentication failed - no token received' },
        { status: 500 }
      );
    }

    // Create response with user data
    const response = NextResponse.json(
      {
        message: 'Signed in successfully',
        user: data.user,
      },
      { status: 200 }
    );

    // Set cookie on the frontend domain (localhost:3000)
    // This ensures the browser can access it for subsequent requests
    response.cookies.set('better-auth.session.token', token, {
      httpOnly: false, // Allow client-side reading for session checks
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'lax',
      maxAge: 60 * 60 * 24 * 7, // 7 days
      path: '/',
    });

    console.log('[AUTH] Cookie set successfully for user:', data.user.email);

    return response;
  } catch (error) {
    console.error('[AUTH] Signin error:', error);

    return NextResponse.json(
      { error: 'An error occurred during signin. Please try again.' },
      { status: 500 }
    );
  }
}
