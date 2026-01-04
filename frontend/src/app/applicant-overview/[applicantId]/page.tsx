'use client';

import { useParams } from 'next/navigation';
import { ApplicantOverview } from '../components/ApplicantOverview';

export default function ApplicantOverviewPage() {
  const params = useParams();
  const applicantId = params?.applicantId;

  if (!applicantId || Array.isArray(applicantId)) {
    return <div>Invalid applicant ID</div>;
  }

  return <ApplicantOverview applicantId={parseInt(applicantId)} />;
} 