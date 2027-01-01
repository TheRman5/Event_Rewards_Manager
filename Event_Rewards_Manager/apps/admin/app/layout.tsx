import './globals.css';
import type { Metadata } from 'next';
export const metadata: Metadata = { title: 'Event Tracking Admin', description: 'Event management dashboard' };
export default function RootLayout({children}:{children:React.ReactNode}) {
  return <html lang="en"><body><header><strong>Event Tracking | Admin</strong></header>{children}</body></html>;
}
