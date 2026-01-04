'use client';

export default function ApplicantOverviewLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="applicant-overview-layout">
      {children}
    </div>
  );
} 