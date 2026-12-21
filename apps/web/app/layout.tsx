export const metadata = {
  title: "Intro ML Tutor",
  description: "Adaptive tutor for Intro to Machine Learning",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
