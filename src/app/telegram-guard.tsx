/**
 * Telegram Guard - Prevents app from loading outside Telegram
 * This script ensures the app only works within Telegram WebApp
 */

'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';

interface TelegramWebApp {
  initData: string;
  initDataUnsafe: any;
  version: string;
  platform: string;
  colorScheme: 'light' | 'dark';
  themeParams: any;
  isExpanded: boolean;
  viewportHeight: number;
  viewportStableHeight: number;
  headerColor: string;
  backgroundColor: string;
  isClosingConfirmationEnabled: boolean;
  BackButton: any;
  MainButton: any;
  HapticFeedback: any;
  CloudStorage: any;
  BiometricManager: any;
  ready: () => void;
  expand: () => void;
  close: () => void;
  sendData: (data: any) => void;
  switchInlineQuery: (query: string, choose_chat_types?: string[]) => void;
  openLink: (url: string, options?: { try_instant_view?: boolean }) => void;
  openTelegramLink: (url: string) => void;
  openInvoice: (url: string, callback?: (status: string) => void) => void;
  showPopup: (params: any, callback?: (button_id: string) => void) => void;
  showAlert: (message: string, callback?: () => void) => void;
  showConfirm: (message: string, callback?: (confirmed: boolean) => void) => void;
  showScanQrPopup: (params: any, callback?: (text: string) => void) => void;
  closeScanQrPopup: () => void;
  readTextFromClipboard: (callback?: (text: string) => void) => void;
  requestWriteAccess: (callback?: (granted: boolean) => void) => void;
  requestContact: (callback?: (granted: boolean) => void) => void;
}

declare global {
  interface Window {
    Telegram?: {
      WebApp: TelegramWebApp;
    };
  }
}

interface TelegramGuardProps {
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

export function TelegramGuard({ children, fallback }: TelegramGuardProps) {
  const [isTelegram, setIsTelegram] = useState<boolean | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const checkTelegramEnvironment = () => {
      // Check if we're in Telegram WebApp
      const isInTelegram = !!(
        window.Telegram?.WebApp &&
        window.Telegram.WebApp.initData &&
        window.Telegram.WebApp.initData.length > 0
      );

      // Additional checks for Telegram environment
      const userAgent = navigator.userAgent.toLowerCase();
      const isTelegramUserAgent = userAgent.includes('telegram');
      
      // Check for Telegram WebApp specific properties
      const hasTelegramProperties = !!(
        window.Telegram?.WebApp?.version &&
        window.Telegram?.WebApp?.platform
      );

      const isTelegramEnvironment = isInTelegram || (isTelegramUserAgent && hasTelegramProperties);

      setIsTelegram(isTelegramEnvironment);
      setIsLoading(false);

      if (!isTelegramEnvironment) {
        // Log the attempt to access outside Telegram
        console.warn('Access attempt outside Telegram detected');
        
        // Optional: Send analytics about unauthorized access
        if (typeof window !== 'undefined' && window.gtag) {
          window.gtag('event', 'unauthorized_access', {
            'event_category': 'security',
            'event_label': 'outside_telegram'
          });
        }
      }
    };

    // Check immediately
    checkTelegramEnvironment();

    // Also check after a short delay to catch dynamic loading
    const timeoutId = setTimeout(checkTelegramEnvironment, 1000);

    // Listen for Telegram WebApp ready event
    const handleTelegramReady = () => {
      checkTelegramEnvironment();
    };

    if (window.Telegram?.WebApp) {
      window.Telegram.WebApp.ready();
      window.Telegram.WebApp.expand();
    }

    // Add event listener for Telegram WebApp events
    window.addEventListener('telegram-web-app-ready', handleTelegramReady);

    return () => {
      clearTimeout(timeoutId);
      window.removeEventListener('telegram-web-app-ready', handleTelegramReady);
    };
  }, []);

  // Show loading state
  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-background">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">در حال بارگذاری...</p>
        </div>
      </div>
    );
  }

  // Show fallback if not in Telegram
  if (isTelegram === false) {
    if (fallback) {
      return <>{fallback}</>;
    }

    return (
      <div className="flex items-center justify-center min-h-screen bg-background text-foreground">
        <div className="text-center max-w-md mx-auto p-6">
          <div className="mb-6">
            <div className="w-20 h-20 mx-auto mb-4 bg-primary/10 rounded-full flex items-center justify-center">
              <svg className="w-10 h-10 text-primary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
            </div>
            <h1 className="text-2xl font-bold mb-2">دسترسی محدود</h1>
            <p className="text-muted-foreground">
              این برنامه فقط در محیط تلگرام قابل استفاده است.
            </p>
          </div>
          
          <div className="space-y-4">
            <div className="bg-card border border-border rounded-lg p-4">
              <h3 className="font-semibold mb-2">نحوه دسترسی:</h3>
              <ol className="text-sm text-muted-foreground space-y-1 list-decimal list-inside">
                <li>ربات KERASEH Swap را در تلگرام باز کنید</li>
                <li>دستور /start را ارسال کنید</li>
                <li>از منوی ربات گزینه "تبدیل ارز" را انتخاب کنید</li>
              </ol>
            </div>
            
            <div className="flex flex-col sm:flex-row gap-2">
              <a
                href="https://t.me/your_bot_username"
                target="_blank"
                rel="noopener noreferrer"
                className="flex-1 bg-primary text-primary-foreground px-4 py-2 rounded-lg text-center font-medium hover:bg-primary/90 transition-colors"
              >
                باز کردن ربات در تلگرام
              </a>
              <button
                onClick={() => window.location.reload()}
                className="flex-1 bg-secondary text-secondary-foreground px-4 py-2 rounded-lg font-medium hover:bg-secondary/80 transition-colors"
              >
                تلاش مجدد
              </button>
            </div>
          </div>
          
          <div className="mt-6 text-xs text-muted-foreground">
            <p>اگر در تلگرام هستید و این پیام را می‌بینید، لطفاً صفحه را رفرش کنید.</p>
          </div>
        </div>
      </div>
    );
  }

  // Render children if in Telegram
  return <>{children}</>;
}

// Hook to check if we're in Telegram
export function useTelegram() {
  const [telegram, setTelegram] = useState<TelegramWebApp | null>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    const checkTelegram = () => {
      if (window.Telegram?.WebApp) {
        setTelegram(window.Telegram.WebApp);
        setIsReady(true);
        
        // Initialize Telegram WebApp
        window.Telegram.WebApp.ready();
        window.Telegram.WebApp.expand();
      }
    };

    checkTelegram();
    
    // Listen for Telegram WebApp ready event
    window.addEventListener('telegram-web-app-ready', checkTelegram);
    
    return () => {
      window.removeEventListener('telegram-web-app-ready', checkTelegram);
    };
  }, []);

  return { telegram, isReady };
}

// Utility function to validate Telegram environment
export function isTelegramEnvironment(): boolean {
  if (typeof window === 'undefined') return false;
  
  return !!(
    window.Telegram?.WebApp &&
    window.Telegram.WebApp.initData &&
    window.Telegram.WebApp.initData.length > 0
  );
}

// Utility function to get Telegram user data
export function getTelegramUser() {
  if (!isTelegramEnvironment()) return null;
  
  try {
    const initDataUnsafe = window.Telegram?.WebApp?.initDataUnsafe;
    return initDataUnsafe?.user || null;
  } catch (error) {
    console.error('Error getting Telegram user:', error);
    return null;
  }
}

// Utility function to get Telegram init data
export function getTelegramInitData(): string {
  if (!isTelegramEnvironment()) return '';
  
  return window.Telegram?.WebApp?.initData || '';
}

// Utility function to show Telegram alert
export function showTelegramAlert(message: string, callback?: () => void) {
  if (!isTelegramEnvironment()) {
    alert(message);
    if (callback) callback();
    return;
  }
  
  window.Telegram?.WebApp?.showAlert(message, callback);
}

// Utility function to show Telegram confirm
export function showTelegramConfirm(message: string, callback?: (confirmed: boolean) => void) {
  if (!isTelegramEnvironment()) {
    const confirmed = confirm(message);
    if (callback) callback(confirmed);
    return;
  }
  
  window.Telegram?.WebApp?.showConfirm(message, callback);
}

// Utility function to close Telegram WebApp
export function closeTelegramWebApp() {
  if (!isTelegramEnvironment()) {
    window.close();
    return;
  }
  
  window.Telegram?.WebApp?.close();
}