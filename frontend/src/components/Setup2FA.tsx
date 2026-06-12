import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { QRCodeSVG } from 'qrcode.react';

export default function Setup2FA() {
  const [searchParams] = useSearchParams();
  const email = searchParams.get('email') || '';
  const navigate = useNavigate();

  const [qrUri, setQrUri] = useState('');
  const [secret, setSecret] = useState('');
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [loadError, setLoadError] = useState('');
  const [loading, setLoading] = useState(true);

  // On mount: call /setup-2fa to get the QR URI
  useEffect(() => {
    if (!email) {
      setLoadError('No email found. Please register again.');
      setLoading(false);
      return;
    }

    fetch('http://localhost:8000/setup-2fa', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    })
      .then((r) => r.json())
      .then((data) => {
        if (data.qr_uri) {
          setQrUri(data.qr_uri);
          setSecret(data.secret);
        } else {
          setLoadError(data.detail || 'Failed to generate QR code.');
        }
      })
      .catch(() => setLoadError('Could not reach the server.'))
      .finally(() => setLoading(false));
  }, [email]);

  const handleConfirm = async (e: FormEvent) => {
    e.preventDefault();
    setError('');

    try {
      const response = await fetch('http://localhost:8000/confirm-2fa', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, code }),
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.detail || 'Invalid code. Try again.');
        return;
      }

      navigate('/login?setup=done');
    } catch {
      setError('An error occurred. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-900">
        <p className="text-gray-400">Setting up 2FA…</p>
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-900 p-4">
        <div className="glass w-full max-w-md p-8 rounded-2xl text-center">
          <p className="text-red-400 mb-4">{loadError}</p>
          <Link to="/register" className="text-indigo-400 hover:text-indigo-300">Back to Register</Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-900 p-4">
      <div className="glass w-full max-w-md p-8 rounded-2xl shadow-xl">
        <div className="text-center mb-6">
          <h1 className="text-3xl font-bold text-white mb-2">Set Up 2FA</h1>
          <p className="text-gray-400 text-sm">
            Scan this QR code with <span className="text-white">Google Authenticator</span> or{' '}
            <span className="text-white">Authy</span>, then enter the 6-digit code to confirm.
          </p>
        </div>

        {/* QR Code */}
        <div className="flex justify-center mb-4">
          <div className="bg-white p-3 rounded-xl">
            <QRCodeSVG value={qrUri} size={180} />
          </div>
        </div>

        {/* Manual secret fallback */}
        <div className="mb-6 text-center">
          <p className="text-gray-500 text-xs mb-1">Can't scan? Enter this key manually:</p>
          <code className="text-indigo-300 text-sm tracking-widest break-all">{secret}</code>
        </div>

        {error && (
          <div className="bg-red-500/20 border border-red-500/50 text-red-200 p-3 rounded-lg mb-4 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleConfirm} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">
              Confirmation Code
            </label>
            <input
              type="text"
              required
              minLength={6}
              maxLength={6}
              inputMode="numeric"
              pattern="[0-9]{6}"
              autoFocus
              className="w-full bg-gray-800/50 border border-gray-700 rounded-lg px-4 py-3 text-white text-center tracking-widest text-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
              placeholder="123456"
              value={code}
              onChange={(e) => setCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
            />
          </div>

          <button
            type="submit"
            className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-3 px-4 rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 focus:ring-offset-gray-900"
          >
            Confirm &amp; Enable 2FA
          </button>
        </form>
      </div>
    </div>
  );
}
