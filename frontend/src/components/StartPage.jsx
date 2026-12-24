import React, { useState, useRef, useEffect } from 'react';

const StartPage = ({ onStart }) => {
  const [userName, setUserName] = useState('');
  const [email, setEmail] = useState('');
  const [emailStatus, setEmailStatus] = useState(null);
  const [showAuthWarning, setShowAuthWarning] = useState(false);
  const [oauthStatus, setOauthStatus] = useState(null);
  const [user, setUser] = useState(null);
  const signupRef = useRef(null);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await fetch('/api/user');
        const data = await response.json();
        if (response.ok && data.success && data.user) {
          setUser(data.user);
          setUserName(data.user.name || '');
          setEmail(data.user.email || '');
        }
      } catch (e) {
        console.error('Failed to fetch user:', e);
      }
    };
    fetchUser();
  }, []);

  // Handle OAuth start: fetch the authorization URL from the backend,
  // then navigate to it so the provider login flow completes.
  const handleOAuthStart = async (provider) => {
    try {
      const response = await fetch(`/api/auth/${provider}/start`);
      const data = await response.json();
      if (response.ok && data.success && data.authorization_url) {
        // Redirect to the provider's authorization page
        window.location.href = data.authorization_url;
      } else {
        setOauthStatus({
          error: data.error || `Failed to start ${provider} login`
        });
      }
    } catch (e) {
      setOauthStatus({
        error: `Failed to start ${provider} login: ${e.message}`
      });
    }
  };

  const handleStart = () => {
    if (!userName.trim() || !email.trim()) {
      setShowAuthWarning(true);
      signupRef.current?.scrollIntoView({ behavior: 'smooth' });
      document.getElementById('userName')?.focus();
      return;
    }
    onStart(userName.trim(), email.trim());
  };

  const handleEmailSignup = async (e) => {
    if (e) e.preventDefault();
    if (!email.trim() || !email.includes('@')) {
      setEmailStatus({ error: 'Enter a valid email address' });
      return;
    }

    try {
      const response = await fetch('/api/email-signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email.trim() }),
      });
      const data = await response.json();

      if (response.ok && data.success) {
        setEmailStatus({ success: 'Successfully subscribed!' });
      } else {
        setEmailStatus({ error: data.error || 'Something went wrong' });
      }
    } catch {
      setEmailStatus({ error: 'Something went wrong' });
    }
  };

  return (
    <section className="start-main">
      <div className="container">
        <div className="hero-section">
          <h1 className="hero-title">Brain Frame</h1>
          <p className="hero-sub">
            50 scientifically calibrated questions. Complex IRT scoring. Evaluate your true cognitive potential.
          </p>
          <div className="hero-actions" style={{ flexDirection: 'column', alignItems: 'center' }}>
            <div style={{ display: 'flex', gap: '16px', justifyContent: 'center', flexWrap: 'wrap' }}>
              <button onClick={() => signupRef.current?.scrollIntoView({ behavior: 'smooth' })} className="btn btn-secondary">
                Learn more
                <svg className="arrow-right" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path d="M5 12h14" strokeLinecap="round" />
                  <path d="m12 5 7 7-7 7" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </button>
              <button
                onClick={handleStart}
                className="btn btn-primary"
                style={showAuthWarning && (!userName.trim() || !email.trim()) ? {
                  border: '2px solid var(--accent)',
                  color: 'var(--accent)',
                  background: 'var(--accent-soft)'
                } : {}}
              >
                Start test
                <svg className="arrow-right" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path d="M5 12h14" strokeLinecap="round" />
                  <path d="m12 5 7 7-7 7" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </button>
            </div>
            {showAuthWarning && (!userName.trim() || !email.trim()) && (
              <p style={{
                color: 'var(--accent)',
                fontSize: '13px',
                fontWeight: '500',
                marginTop: '12px',
                textAlign: 'center'
              }}>
                Authorization is needed to start the test. Please fill your details below.
              </p>
            )}
          </div>
        </div>

        <div className="feature-cards">
          <div className="feature-card">
            <h3>Reasoning</h3>
            <p>Complex pattern logic and abstract sequence completion.</p>
          </div>
          <div className="feature-card">
            <h3>Verbal</h3>
            <p>Vocabulary, analogy, and language comprehension.</p>
          </div>
          <div className="feature-card">
            <h3>Spatial</h3>
            <p>Visualization and mental rotation of shapes.</p>
          </div>
        </div>

        <div className="signup-section" ref={signupRef}>
          <div className="signup-container">
            <div className="signup-card">
              <h2>Authorization</h2>
              {user ? (
                <p>
                  Signed in as <strong>{user.name}</strong> ({user.provider ? user.provider.charAt(0).toUpperCase() + user.provider.slice(1) : 'email'}) — you're ready to start the test.
                </p>
              ) : (
                <p>Enter your details to begin the assessment.</p>
              )}
              <form onSubmit={handleEmailSignup}>
                <div className="name-field">
                  <label className="label" htmlFor="userName">Name</label>
                  <input
                    id="userName"
                    type="text"
                    className="input"
                    placeholder="Your name"
                    value={userName}
                    onChange={(e) => setUserName(e.target.value)}
                    required
                  />
                  <label className="label" htmlFor="email">Email</label>
                  <input
                    id="email"
                    type="email"
                    className="input"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                  {emailStatus && (
                    <p className="feedback">
                      {emailStatus.error || emailStatus.success}
                    </p>
                  )}
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={handleStart}
                    style={{ width: '100%', marginTop: '12px' }}
                  >
                    Confirm & Start Test
                    <svg className="arrow-right" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                      <path d="M5 12h14" strokeLinecap="round" />
                      <path d="m12 5 7 7-7 7" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>

        <div className="social-section">
          <div className="social-buttons">
            <button className="btn btn-ghost" onClick={() => handleOAuthStart('google')}>
              <svg className="icon icon-sm" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h3a1 1 0 001-1v-1a1 1 0 00-1-1h-3a1 1 0 00-1 1v1a1 1 0 001 1zm15 7h-3v-3a1 1 0 00-1-1H7v-3a1 1 0 00-1-1H2a1 1 0 00-1 1v5a1 1 0 001 1h3a1 1 0 001 1v3a1 1 0 001 1h5a1 1 0 001-1v-3a1 1 0 001-1h3a1 1 0 001 1v-3a1 1 0 001-1z" />
              </svg>
              Google
            </button>
            <button className="btn btn-ghost" onClick={() => handleOAuthStart('github')}>
              <svg className="icon icon-sm" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 00-.94-2.61c3.14-.35 6.44-1.54 6.44-4.78 0-0.84-.04-2.01-.13-3.21m14 0v3.87c0 2.84-3.63 4.33-7 3a7.32 7.32 0 002.59-4m1-11.5V4c-3.26-.78-7-2.24-7-2.24-4 0-7 1.25-7 2.9v1.5c0 0-1-0.48-1-1v-1.5c0-0 0-1 0-1h4v1.36l4.11-1.92v4.74c-2 0.26-2.1 1-2.1 1h1.42l-1 1h-1.42c-3.26 0-4.24 0.26-5.19 0.87l-1.59 0.98v2.54c0-1.07 0.5-2.08 1.48-2.64l-1.08 0.5c-0.87 0.49-1.02 1.42-1.02 2.27v3.06c0 0.85-0.15 1.78-1.02 2.27l1.08 0.5c0.98 0.56 1.48 1.57 1.48 2.64v2.54l1.59-0.98c0.95-0.61 1.93-0.87 5.19-0.87h1.42l1-1h1.42c0 0 0.1-1 0.1-1v-4.74l-4.11-1.92v-1.36h-4v-1.36c0 0-1-0.48-1-1v1.36c0 0 1-0.48 1-1v4.74c0 0 0.1-1 0.1-1h-4v1.36l4.11-1.92v1.36h4v1.36c0 0 0.1-1 0.1-1v-1.36c0 0-0.1-1-0.1-1z" />
              </svg>
              GitHub
            </button>
            <button className="btn btn-ghost" onClick={() => handleOAuthStart('twitter')}>
              <svg className="icon icon-sm" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path d="M23 3a10.9 10.9 0 01-3.14 1.53 4.48 4.48 0 00-7.86 3v1A10.66 10.66 0 013 4s-4 9 5 13a11.64 11.64 0 01-7 2c9 5 20 0 20-11.5a4.5 4.5 0 00-.08-.83A7.72 7.72 0 0023 3z" />
              </svg>
              Twitter
            </button>
          </div>
          <p style={{ marginBottom: 16, color: 'var(--muted)', fontSize: '14px' }}>
            Or sign in with email above
          </p>
          {oauthStatus && (
            <p style={{ color: 'var(--accent)', fontSize: '13px', fontWeight: '500', marginTop: '12px', textAlign: 'center' }}>
              {oauthStatus.error}
            </p>
          )}
        </div>

        <footer className="site-footer">
          <span>Brain Frame</span>
        </footer>
      </div>
    </section>
  );
};

export default StartPage;