import React, { useEffect } from 'react';
import {
  Check,
  Copy,
  ShieldCheck,
  Sparkles,
  UserCheck,
  X,
} from 'lucide-react';

export interface DemoAccount {
  role: 'ADMIN' | 'STAFF';
  username: string;
  password: string;
  title: string;
  description: string;
  buttonLabel: string;
  badgeClass: string;
  buttonClass: string;
  icon: typeof ShieldCheck;
}

export const DEMO_ACCOUNTS: DemoAccount[] = [
  {
    role: 'ADMIN',
    username: 'admin',
    password: 'admin123',
    title: 'Admin Account',
    description:
      'Full access: create, edit & delete products, manage stock thresholds, view low-stock alerts, run POS billing, and download PDF invoices.',
    buttonLabel: 'Login as Admin (Full Access)',
    badgeClass:
      'bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300',
    buttonClass:
      'bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm',
    icon: ShieldCheck,
  },
  {
    role: 'STAFF',
    username: 'staff',
    password: 'staff123',
    title: 'Staff Account',
    description:
      'POS & Billing access: view inventory & low-stock alerts, create customer orders with atomic stock deduction, and download PDF invoices.',
    buttonLabel: 'Login as Staff (POS & Billing)',
    badgeClass:
      'bg-sky-100 text-sky-700 dark:bg-sky-900/40 dark:text-sky-300',
    buttonClass:
      'bg-slate-800 hover:bg-slate-900 dark:bg-slate-700 dark:hover:bg-slate-600 text-white shadow-sm',
    icon: UserCheck,
  },
];

interface DemoGuideModalProps {
  open: boolean;
  onClose: () => void;
  onQuickLogin: (username: string, password: string) => Promise<void>;
  loadingRole?: 'ADMIN' | 'STAFF' | null;
  error?: string;
}

export const DemoGuideModal: React.FC<DemoGuideModalProps> = ({
  open,
  onClose,
  onQuickLogin,
  loadingRole = null,
  error = '',
}) => {
  const [copiedField, setCopiedField] = React.useState<string | null>(null);

  useEffect(() => {
    if (!open) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  const copyValue = async (key: string, value: string) => {
    try {
      await navigator.clipboard.writeText(value);
      setCopiedField(key);
      setTimeout(() => setCopiedField(null), 1500);
    } catch {
      // Clipboard API unavailable; ignore gracefully
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 backdrop-blur-sm p-4"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-labelledby="demo-guide-title"
    >
      <div
        className="w-full max-w-2xl rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-2xl overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between bg-gradient-to-r from-indigo-50/80 to-slate-50 dark:from-indigo-950/40 dark:to-slate-900">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-indigo-600 text-white">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <h2 id="demo-guide-title" className="text-lg font-bold">
                Demo Credentials &amp; Quick Login
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Explore Admin &amp; Staff workflows in one click with seeded inventory data.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close Demo Credentials"
            className="p-1.5 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-200/60 dark:hover:bg-slate-800 transition-colors"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-4">
          {error && (
            <div className="p-3 rounded-lg bg-rose-50 dark:bg-rose-950/50 text-rose-600 dark:text-rose-300 text-sm">
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {DEMO_ACCOUNTS.map((account) => {
              const Icon = account.icon;
              const isLoading = loadingRole === account.role;
              return (
                <div
                  key={account.role}
                  className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 p-4 flex flex-col justify-between gap-4"
                >
                  <div className="space-y-3">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2 font-semibold text-sm">
                        <Icon className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
                        <span>{account.title}</span>
                      </div>
                      <span
                        className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${account.badgeClass}`}
                      >
                        {account.role}
                      </span>
                    </div>

                    <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                      {account.description}
                    </p>

                    <div className="rounded-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 p-2.5 space-y-1.5 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="text-slate-500 dark:text-slate-400">
                          Username:
                        </span>
                        <button
                          type="button"
                          onClick={() =>
                            copyValue(`${account.role}-user`, account.username)
                          }
                          className="inline-flex items-center gap-1 font-mono font-semibold text-slate-800 dark:text-slate-200 hover:text-indigo-600 dark:hover:text-indigo-400"
                          title="Copy username"
                        >
                          {account.username}
                          {copiedField === `${account.role}-user` ? (
                            <Check className="h-3 w-3 text-emerald-500" />
                          ) : (
                            <Copy className="h-3 w-3 opacity-60" />
                          )}
                        </button>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-slate-500 dark:text-slate-400">
                          Password:
                        </span>
                        <button
                          type="button"
                          onClick={() =>
                            copyValue(`${account.role}-pass`, account.password)
                          }
                          className="inline-flex items-center gap-1 font-mono font-semibold text-slate-800 dark:text-slate-200 hover:text-indigo-600 dark:hover:text-indigo-400"
                          title="Copy password"
                        >
                          {account.password}
                          {copiedField === `${account.role}-pass` ? (
                            <Check className="h-3 w-3 text-emerald-500" />
                          ) : (
                            <Copy className="h-3 w-3 opacity-60" />
                          )}
                        </button>
                      </div>
                    </div>
                  </div>

                  <button
                    type="button"
                    disabled={loadingRole !== null}
                    onClick={() =>
                      onQuickLogin(account.username, account.password)
                    }
                    className={`w-full py-2.5 px-3 rounded-lg text-xs font-semibold transition-colors disabled:opacity-50 ${account.buttonClass}`}
                  >
                    {isLoading ? 'Signing in...' : account.buttonLabel}
                  </button>
                </div>
              );
            })}
          </div>
        </div>

        {/* Footer */}
        <div className="px-6 py-3.5 border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/80 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500 dark:text-slate-400">
          <span>
            Tip: Re-open anytime via the <strong>Demo Guide</strong> button.
          </span>
          <button
            type="button"
            onClick={onClose}
            className="px-3 py-1.5 rounded-lg font-medium border border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          >
            Sign in manually
          </button>
        </div>
      </div>
    </div>
  );
};
