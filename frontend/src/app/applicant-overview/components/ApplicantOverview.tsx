'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import styles from './ApplicantOverview.module.css';

interface TestResult {
  parameter: string;
  value: string;
  unit: string;
  normal_range: string;
  is_within_range: boolean;
}

interface Document {
  id: number;
  file_name: string;
  test_types: string[];
  upload_date: string;
  summary: string;
  abnormalities: string;
  risk_factors: string;
  table_data?: Record<string, TestResult[]>;
}

interface MedicalPackage {
  id: number;
  name: string;
  description: string;
  min_age: number;
  max_age: number;
  medical_tests: {
    test_name: string[];
  };
}

interface Applicant {
  id: number;
  first_name: string;
  last_name: string;
  age: number;
  gender: string;
  aadhaar_number: string;
  adverse_medical_history: boolean;
  selected_package_id: number;
  documents: Document[];
}

export function ApplicantOverview({ applicantId }: { applicantId: number }) {
  const router = useRouter();
  const [applicant, setApplicant] = useState<Applicant | null>(null);
  const [selectedPackage, setSelectedPackage] = useState<MedicalPackage | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);

        // Fetch applicant data
        const applicantResponse = await fetch(`http://localhost:8085/api/v1/applicants/${applicantId}`);
        if (!applicantResponse.ok) throw new Error('Failed to fetch applicant data');
        const applicantData = await applicantResponse.json();
        setApplicant(applicantData);

        // Fetch package data if applicant has a selected package
        if (applicantData.selected_package_id) {
          const packagesResponse = await fetch('http://localhost:8085/api/v1/medical-packages');
          if (!packagesResponse.ok) throw new Error('Failed to fetch packages');
          const packages = await packagesResponse.json();
          const selectedPkg = packages.find((pkg: MedicalPackage) => pkg.id === applicantData.selected_package_id);
          setSelectedPackage(selectedPkg || null);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An error occurred');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [applicantId]);

  const calculateCompletionPercentage = () => {
    if (!applicant || !selectedPackage) return 0;
    const totalTests = selectedPackage.medical_tests.test_name.length;
    const completedTests = applicant.documents.length;
    return Math.round((completedTests / totalTests) * 100);
  };

  const getAbnormalitiesSummary = () => {
    if (!applicant?.documents) return [];
    return applicant.documents.flatMap(doc => 
      doc.abnormalities ? doc.abnormalities.split('|').map(item => item.trim()) : []
    );
  };

  const getRiskFactorsSummary = () => {
    if (!applicant?.documents) return [];
    return applicant.documents.flatMap(doc => 
      doc.risk_factors ? doc.risk_factors.split('|').map(item => item.trim()) : []
    );
  };

  if (loading) {
    return <div className={styles.loading}>Loading applicant data...</div>;
  }

  if (error) {
    return <div className={styles.error}>{error}</div>;
  }

  if (!applicant) {
    return <div className={styles.error}>Applicant not found</div>;
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div className={styles.headerLeft}>
          <button 
            className={styles.backButton}
            onClick={() => router.push('/dashboard')}
            title="Back to Dashboard"
          >
            <svg 
              width="24" 
              height="24" 
              viewBox="0 0 24 24" 
              fill="none" 
              xmlns="http://www.w3.org/2000/svg"
            >
              <path 
                d="M20 11H7.83L13.42 5.41L12 4L4 12L12 20L13.41 18.59L7.83 13H20V11Z" 
                fill="currentColor"
              />
            </svg>
          </button>
          <h1>Applicant Overview</h1>
        </div>
        <div className={styles.completionStatus}>
          <div className={styles.progressBar}>
            <div 
              className={styles.progressFill} 
              style={{ width: `${calculateCompletionPercentage()}%` }}
            />
          </div>
          <span>{calculateCompletionPercentage()}% Complete</span>
        </div>
      </div>

      <div className={styles.content}>
        <section className={styles.section}>
          <h2>Personal Information</h2>
          <div className={styles.infoGrid}>
            <div className={styles.infoItem}>
              <label>Name</label>
              <span>{`${applicant.first_name} ${applicant.last_name}`}</span>
            </div>
            <div className={styles.infoItem}>
              <label>Age</label>
              <span>{applicant.age}</span>
            </div>
            <div className={styles.infoItem}>
              <label>Gender</label>
              <span>{applicant.gender}</span>
            </div>
            <div className={styles.infoItem}>
              <label>Aadhaar Number</label>
              <span>{`********${applicant.aadhaar_number.slice(-4)}`}</span>
            </div>
            <div className={styles.infoItem}>
              <label>Medical History</label>
              <span>{applicant.adverse_medical_history ? 'Has adverse history' : 'No adverse history'}</span>
            </div>
          </div>
        </section>

        <section className={styles.section}>
          <h2>Selected Package</h2>
          {selectedPackage ? (
            <div className={styles.packageInfo}>
              <h3>{selectedPackage.name}</h3>
              <p>{selectedPackage.description}</p>
              <div className={styles.testList}>
                <h4>Required Tests:</h4>
                <ul>
                  {selectedPackage.medical_tests.test_name.map((test, index) => {
                    const isCompleted = applicant.documents.some(doc => 
                      doc.test_types && doc.test_types.includes(test)
                    );
                    return (
                      <li key={index} className={isCompleted ? styles.completed : styles.pending}>
                        <span className={styles.testName}>{test}</span>
                        {isCompleted ? (
                          <span className={styles.statusIndicator}>
                            <span className={styles.statusIcon}>✓</span>
                            <span className={styles.statusText}>Uploaded</span>
                          </span>
                        ) : (
                          <span className={styles.statusIndicator}>
                            <span className={styles.pendingIcon}>!</span>
                            <span className={styles.statusText}>Pending</span>
                          </span>
                        )}
                      </li>
                    );
                  })}
                </ul>
              </div>
            </div>
          ) : (
            <p>No package selected</p>
          )}
        </section>

        <section className={styles.section}>
          <h2>Medical Insights</h2>
          <div className={styles.insights}>
            <div className={styles.insightColumn}>
              <h3>Abnormalities</h3>
              <ul className={styles.insightList}>
                {getAbnormalitiesSummary().map((abnormality, index) => (
                  <li key={index}>{abnormality}</li>
                ))}
                {getAbnormalitiesSummary().length === 0 && (
                  <li className={styles.noData}>No abnormalities detected</li>
                )}
              </ul>
            </div>
            <div className={styles.insightColumn}>
              <h3>Risk Factors</h3>
              <ul className={styles.insightList}>
                {getRiskFactorsSummary().map((risk, index) => (
                  <li key={index}>{risk}</li>
                ))}
                {getRiskFactorsSummary().length === 0 && (
                  <li className={styles.noData}>No risk factors identified</li>
                )}
              </ul>
            </div>
          </div>
        </section>

        <section className={styles.section}>
          <h2>Document Timeline</h2>
          <div className={styles.timeline}>
            {applicant.documents.length > 0 ? (
              applicant.documents
                .sort((a, b) => new Date(b.upload_date).getTime() - new Date(a.upload_date).getTime())
                .map((doc) => (
                  <div key={doc.id} className={styles.timelineItem}>
                    <div className={styles.timelineDate}>
                      {new Date(doc.upload_date).toLocaleDateString()}
                    </div>
                    <div className={styles.timelineContent}>
                      <h4>{doc.test_types ? doc.test_types.join(', ') : 'Unknown Test'}</h4>
                      <p>{doc.summary}</p>
                    </div>
                  </div>
                ))
            ) : (
              <p className={styles.noData}>No documents uploaded yet</p>
            )}
          </div>
        </section>
      </div>
    </div>
  );
} 