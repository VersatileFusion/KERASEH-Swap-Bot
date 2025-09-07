'use client';
import { TonConnectUIProvider } from '@tonconnect/ui-react';
import { TelegramGuard } from '../telegram-guard';

export default function MainLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const manifestUrl = "https://gist.githubusercontent.com/siandreev/75f1b202534e40e219b2e46344b5b77c/raw/d43c7e09647247e114050212f845774a1f81e33c/tonconnect-manifest.json";

  return (
    <TelegramGuard>
      <TonConnectUIProvider
        manifestUrl={manifestUrl}
        actionsConfiguration={{
          twaReturnUrl: 'https://t.me/tc_twa_demo_bot/start',
        }}
         uiOptions={{
              theme: 'DARK',
              colors: {
                  accent: '#1EEA90',
                  background: {
                      primary: '#1A1A1A',
                      secondary: '#2E2E2E',
                  },
                  text: {
                      primary: '#FFFFFF',
                      secondary: '#9CA3AF'
                  }
              }
          }}
      >
        <main className="container mx-auto max-w-lg">{children}</main>
      </TonConnectUIProvider>
    </TelegramGuard>
  );
}
