
import type { SVGProps } from 'react';

export function TonIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        {...props}
    >
        <circle cx="12" cy="12" r="10" fill="#0098EA" stroke="none" />
        <path d="m12 2 4.9 4.9L12 11.8 7.1 6.9 12 2z" fill="white" />
        <path d="m2 12 4.9-4.9L11.8 12 6.9 16.9 2 12z" fill="white" />
        <path d="m12 22 4.9-4.9L12 12.2l-4.9 4.9L12 22z" fill="white" />
        <path d="M22 12 17.1 16.9 12.2 12 17.1 7.1 22 12z" fill="white" />
    </svg>
  );
}
