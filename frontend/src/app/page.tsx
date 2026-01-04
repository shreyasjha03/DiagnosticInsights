'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const router = useRouter();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (username === 'Neuralkart' && password === 'admin123') {
      router.push('/dashboard');
      setError('');
    } else {
      setError('Invalid credentials');
    }
  };

  return (
    <div className="container">
      {/* Background Elements */}
      <div className="background-glow">
        <div className="glow-1"></div>
        <div className="glow-2"></div>
      </div>

      <div className="login-container">
        {/* Logo and Title */}
        <div className="login-header">
          <h1 className="login-title">NeuralKart</h1>
          <h2 className="login-subtitle">Insurance Onboarding Platform</h2>
        </div>

        {/* Login Form */}
        <div className="login-form">
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="username" className="form-label">
                Username
              </label>
              <input
                id="username"
                name="username"
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="form-input"
                placeholder="Enter your username"
              />
            </div>

            <div className="form-group">
              <label htmlFor="password" className="form-label">
                Password
              </label>
              <input
                id="password"
                name="password"
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="form-input"
                placeholder="Enter your password"
              />
            </div>

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            <button
              type="submit"
              className="login-button"
            >
              Sign in
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
