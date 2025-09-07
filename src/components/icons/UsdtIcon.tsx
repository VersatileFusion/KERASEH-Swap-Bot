
import type { SVGProps } from 'react';

export function UsdtIcon(props: SVGProps<SVGSVGElement>) {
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
      <circle cx="12" cy="12" r="10" fill="#26A17B" stroke="none" />
      <path d="M9 9h6M12 9v6" stroke="white" strokeWidth="2.5" />
    </svg>
  );
}
