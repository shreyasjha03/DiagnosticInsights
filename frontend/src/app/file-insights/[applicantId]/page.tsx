import FileInsights from '../page';

export default function FileInsightsPage({ params }: { params: { applicantId: string } }) {
  return <FileInsights applicantId={parseInt(params.applicantId)} documentId={0} />;
} 