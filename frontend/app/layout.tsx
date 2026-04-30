import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ATM Cash Demand Forecasting | ML Dashboard",
  description: "Machine Learning powered ATM cash demand forecasting system. Real-time predictions, historical analysis, and 7-day forecasts.",
  keywords: ["ATM", "cash forecasting", "machine learning", "demand prediction"],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
