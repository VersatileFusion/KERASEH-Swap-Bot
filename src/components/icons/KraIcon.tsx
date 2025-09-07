
import type { SVGProps } from 'react';

export function KraIcon(props: SVGProps<SVGSVGElement>) {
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
        <circle cx="12" cy="12" r="10" fill="#4B4A94" stroke="none"/>
        <path d="M10.5 17l5-5-5-5" stroke="white" strokeWidth="2.5" />
        <path d="M7 12h8.5"  stroke="white" strokeWidth="2.5"/>
        <path d="M7 7l5 5"  stroke="white" strokeWidth="2.5"/>
    </svg>
  );
}
