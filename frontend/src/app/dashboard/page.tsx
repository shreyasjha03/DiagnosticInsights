'use client';

import { useState, useEffect } from 'react';
import styles from './dashboard.module.css';
import { useRouter } from 'next/navigation';
import Link from 'next/link';

// Types for medical packages
interface MedicalPackage {
  id: number;
  name: string;
  description: string | null;
  min_age: number;
  max_age: number;
  medical_tests: {
    test_name: string[];
  };
}

// Types for applicants
interface Document {
  id: number;
  file_name: string;
}

interface RequiredTest {
  uploaded: boolean;
}

interface RequiredTests {
  [key: string]: RequiredTest;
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
  requiredTests?: RequiredTests;
  pendingTests?: number;
}

interface NewApplicant {
  first_name: string;
  last_name: string;
  age: number;
  gender: string;
  aadhaar_number: string;
  adverse_medical_history: boolean;
  selected_package_id: number;
}

// Mock data for initial development
const mockApplicants = [
  {
    id: 'Z/03/20211',
    name: 'Jexis beart',
    email: 'd.as.be@biotoro.com',
    documentsUploaded: 3,
    documentsPending: 2,
  },
  {
    id: '2010/20218',
    name: 'Jeran ben',
    email: 'icesses@nocodpar.com',
    documentsUploaded: 3,
    documentsPending: 3,
  },
];

// Function to mask Aadhaar number
const maskAadhaar = (aadhaar: string) => {
  return '*'.repeat(aadhaar.length - 2) + aadhaar.slice(-2);
};

export default function Dashboard() {
  const [applicants, setApplicants] = useState<Applicant[]>([]);
  const [showPackagesModal, setShowPackagesModal] = useState(false);
  const [showNewApplicationModal, setShowNewApplicationModal] = useState(false);
  const [packages, setPackages] = useState<MedicalPackage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [applicantsLoading, setApplicantsLoading] = useState(false);
  const [applicantsError, setApplicantsError] = useState<string | null>(null);
  const [newApplicant, setNewApplicant] = useState<NewApplicant>({
    first_name: '',
    last_name: '',
    age: 0,
    gender: 'Male',
    aadhaar_number: '',
    adverse_medical_history: false,
    selected_package_id: 0
  });
  const [submitError, setSubmitError] = useState<string | null>(null);
  const router = useRouter();

  const fetchRequiredTests = async (applicantId: number) => {
    try {
      const response = await fetch(`http://localhost:8085/api/v1/documents/${applicantId}/required-tests`);
      if (!response.ok) {
        throw new Error('Failed to fetch required tests');
      }
      const data = await response.json();
      return data;
    } catch (err) {
      console.error(`Error fetching required tests for applicant ${applicantId}:`, err);
      return null;
    }
  };

  const updateApplicantWithTests = async (applicant: Applicant) => {
    if (!applicant.selected_package_id) return applicant;
    
    const testsData = await fetchRequiredTests(applicant.id);
    if (!testsData) return applicant;

    const pendingTests = Object.values(testsData as RequiredTests)
      .filter((test: RequiredTest) => !test.uploaded)
      .length;
    
    return {
      ...applicant,
      requiredTests: testsData,
      pendingTests
    };
  };

  const calculatePendingTests = (applicant: Applicant, packages: MedicalPackage[]) => {
    if (!applicant.selected_package_id) return null;
    
    const selectedPackage = packages.find(pkg => pkg.id === applicant.selected_package_id);
    if (!selectedPackage) return null;

    const totalRequiredTests = selectedPackage.medical_tests.test_name.length;
    const uploadedTests = applicant.documents.length;
    return totalRequiredTests - uploadedTests;
  };

  const fetchApplicants = async () => {
    try {
      setApplicantsLoading(true);
      setApplicantsError(null);
      const response = await fetch('http://localhost:8085/api/v1/applicants');
      if (!response.ok) {
        throw new Error('Failed to fetch applicants');
      }
      const data = await response.json();
      setApplicants(data);
    } catch (err) {
      setApplicantsError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setApplicantsLoading(false);
    }
  };

  useEffect(() => {
    fetchApplicants();
    fetchPackages();
  }, []);

  const fetchPackages = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await fetch('http://localhost:8085/api/v1/medical-packages');
      if (!response.ok) {
        throw new Error('Failed to fetch packages');
      }
      const data = await response.json();
      setPackages(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitNewApplicant = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError(null);

    try {
      const response = await fetch('http://localhost:8085/api/v1/applicants', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newApplicant),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create applicant');
      }

      const createdApplicant = await response.json();
      setApplicants(prev => [...prev, { ...createdApplicant, documents: [] }]);
      setShowNewApplicationModal(false);
      setNewApplicant({
        first_name: '',
        last_name: '',
        age: 0,
        gender: 'Male',
        aadhaar_number: '',
        adverse_medical_history: false,
        selected_package_id: 0
      });
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : 'An error occurred');
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h1 className={styles.title}>Insurance Onboarding</h1>
        <div className={styles.headerButtons}>
          <Link href="/doctor-search" className={styles.doctorSearchLink}>
            <button className={styles.viewPackagesButton}>
              <svg 
                width="20" 
                height="20" 
                viewBox="0 0 20 20" 
                fill="none" 
                xmlns="http://www.w3.org/2000/svg"
              >
                <path 
                  d="M17.5 10C17.5 10 14.5 15 10 15C5.5 15 2.5 10 2.5 10C2.5 10 5.5 5 10 5C14.5 5 17.5 10 17.5 10Z" 
                  stroke="currentColor" 
                  strokeWidth="1.5" 
                  strokeLinecap="round" 
                  strokeLinejoin="round"
                />
                <circle 
                  cx="10" 
                  cy="10" 
                  r="2.5" 
                  fill="currentColor"
                />
              </svg>
              Doctor Search
            </button>
          </Link>
          <button
            className={styles.viewPackagesButton}
            onClick={() => {
              setShowPackagesModal(true);
              fetchPackages();
            }}
          >
            <svg 
              width="20" 
              height="20" 
              viewBox="0 0 20 20" 
              fill="none" 
              xmlns="http://www.w3.org/2000/svg"
            >
              <path 
                d="M10 12.5C11.3807 12.5 12.5 11.3807 12.5 10C12.5 8.61929 11.3807 7.5 10 7.5C8.61929 7.5 7.5 8.61929 7.5 10C7.5 11.3807 8.61929 12.5 10 12.5Z" 
                fill="currentColor"
              />
              <path 
                d="M17.5 10C17.5 10 14.5 15 10 15C5.5 15 2.5 10 2.5 10C2.5 10 5.5 5 10 5C14.5 5 17.5 10 17.5 10Z" 
                stroke="currentColor" 
                strokeWidth="1.5" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
            View Packages
          </button>
          <button
            className={styles.addButton}
            onClick={() => {
              setShowNewApplicationModal(true);
              fetchPackages();
            }}
          >
            <svg 
              width="20" 
              height="20" 
              viewBox="0 0 20 20" 
              fill="none" 
              xmlns="http://www.w3.org/2000/svg"
            >
              <path 
                d="M10 4V16M4 10H16" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round"
              />
            </svg>
            Add New Application
          </button>
        </div>
      </div>

      {/* New Application Modal */}
      {showNewApplicationModal && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <div className={styles.modalHeader}>
              <h2>New Application</h2>
              <button 
                className={styles.closeButton}
                onClick={() => setShowNewApplicationModal(false)}
              >
                ×
              </button>
            </div>
            <div className={styles.modalContent}>
              <form onSubmit={handleSubmitNewApplicant} className={styles.form}>
                <div className={styles.formGroup}>
                  <label htmlFor="first_name">First Name</label>
                  <input
                    type="text"
                    id="first_name"
                    value={newApplicant.first_name}
                    onChange={(e) => setNewApplicant(prev => ({ ...prev, first_name: e.target.value }))}
                    required
                  />
                </div>
                <div className={styles.formGroup}>
                  <label htmlFor="last_name">Last Name</label>
                  <input
                    type="text"
                    id="last_name"
                    value={newApplicant.last_name}
                    onChange={(e) => setNewApplicant(prev => ({ ...prev, last_name: e.target.value }))}
                    required
                  />
                </div>
                <div className={styles.formGroup}>
                  <label htmlFor="age">Age</label>
                  <input
                    type="number"
                    id="age"
                    min="1"
                    max="120"
                    value={newApplicant.age || ''}
                    onChange={(e) => setNewApplicant(prev => ({ ...prev, age: parseInt(e.target.value) || 0 }))}
                    required
                  />
                </div>
                <div className={styles.formGroup}>
                  <label htmlFor="gender">Gender</label>
                  <select
                    id="gender"
                    value={newApplicant.gender}
                    onChange={(e) => setNewApplicant(prev => ({ ...prev, gender: e.target.value }))}
                    required
                  >
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                <div className={styles.formGroup}>
                  <label htmlFor="aadhaar_number">Aadhaar Number</label>
                  <input
                    type="text"
                    id="aadhaar_number"
                    pattern="\d{12}"
                    title="Please enter a valid 12-digit Aadhaar number"
                    value={newApplicant.aadhaar_number}
                    onChange={(e) => setNewApplicant(prev => ({ ...prev, aadhaar_number: e.target.value }))}
                    required
                  />
                </div>
                <div className={styles.formGroup}>
                  <label htmlFor="selected_package_id">Medical Package</label>
                  <select
                    id="selected_package_id"
                    value={newApplicant.selected_package_id || ''}
                    onChange={(e) => setNewApplicant(prev => ({ ...prev, selected_package_id: parseInt(e.target.value) }))}
                    required
                  >
                    <option value="">Select a package</option>
                    {packages.map(pkg => (
                      <option key={pkg.id} value={pkg.id}>
                        {pkg.name} (Age {pkg.min_age}-{pkg.max_age})
                      </option>
                    ))}
                  </select>
                </div>
                <div className={styles.formGroup}>
                  <label className={styles.checkboxLabel}>
                    <input
                      type="checkbox"
                      checked={newApplicant.adverse_medical_history}
                      onChange={(e) => setNewApplicant(prev => ({ ...prev, adverse_medical_history: e.target.checked }))}
                    />
                    Has Adverse Medical History
                  </label>
                </div>
                {submitError && <div className={styles.error}>{submitError}</div>}
                <div className={styles.formActions}>
                  <button type="submit" className={styles.submitButton}>Create Application</button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      {/* Packages Modal */}
      {showPackagesModal && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <div className={styles.modalHeader}>
              <h2>Medical Packages</h2>
              <button 
                className={styles.closeButton}
                onClick={() => setShowPackagesModal(false)}
              >
                ×
              </button>
            </div>
            <div className={styles.modalContent}>
              {loading && <div className={styles.loading}>Loading packages...</div>}
              {error && <div className={styles.error}>{error}</div>}
              {!loading && !error && (
                <div className={styles.packagesGrid}>
                  {packages.map((pkg) => (
                    <div key={pkg.id} className={styles.packageCard}>
                      <h3>{pkg.name}</h3>
                      <p className={styles.packageDescription}>{pkg.description}</p>
                      <div className={styles.packageDetails}>
                        <span>Age Range: {pkg.min_age} - {pkg.max_age} years</span>
                      </div>
                      <div className={styles.testList}>
                        <h4>Required Tests:</h4>
                        <ul>
                          {pkg.medical_tests.test_name.map((test, index) => (
                            <li key={index}>{test}</li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      <div className={styles.tableContainer}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th>Name</th>
              <th>Aadhaar Number</th>
              <th>ID</th>
              <th>Package</th>
              <th>Documents</th>
              <th>Documents pending</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {applicantsLoading ? (
              <tr>
                <td colSpan={7} className={styles.loadingCell}>Loading applicants...</td>
              </tr>
            ) : applicantsError ? (
              <tr>
                <td colSpan={7} className={styles.errorCell}>{applicantsError}</td>
              </tr>
            ) : applicants.length === 0 ? (
              <tr>
                <td colSpan={7} className={styles.emptyCell}>No applicants found</td>
              </tr>
            ) : (
              applicants.map((applicant) => (
                <tr key={applicant.id}>
                  <td>{`${applicant.first_name} ${applicant.last_name}`}</td>
                  <td>{maskAadhaar(applicant.aadhaar_number)}</td>
                  <td>{applicant.id}</td>
                  <td>
                    {applicant.selected_package_id ? (
                      <span className={styles.packageName}>
                        {loading ? (
                          'Loading...'
                        ) : (
                          packages.find(pkg => pkg.id === applicant.selected_package_id)?.name || 'Package not found'
                        )}
                      </span>
                    ) : (
                      <span className={styles.noPackage}>No package selected</span>
                    )}
                  </td>
                  <td>
                    <div className={styles.documentCount}>
                      <svg 
                        className={styles.documentIcon}
                        viewBox="0 0 24 24" 
                        fill="none" 
                        xmlns="http://www.w3.org/2000/svg"
                      >
                        <path 
                          d="M7 18H17V16H7V18ZM7 14H17V12H7V14ZM7 10H17V8H7V10ZM5 22C4.45 22 3.979 21.804 3.587 21.412C3.195 21.02 2.999 20.549 3 20V4C3 3.45 3.196 2.979 3.588 2.587C3.98 2.195 4.451 1.999 5 2H19C19.55 2 20.021 2.196 20.413 2.588C20.805 2.98 21.001 3.451 21 4V20C21 20.55 20.804 21.021 20.412 21.413C20.02 21.805 19.549 22.001 19 22H5Z" 
                          fill="currentColor"
                        />
                      </svg>
                      {applicant.documents.length} Documents
                    </div>
                  </td>
                  <td>
                    <div className={styles.documentCount}>
                      <svg 
                        className={styles.documentIcon}
                        viewBox="0 0 24 24" 
                        fill="none" 
                        xmlns="http://www.w3.org/2000/svg"
                      >
                        <path 
                          d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2ZM13 17H11V15H13V17ZM13 13H11V7H13V13Z" 
                          fill="currentColor"
                        />
                      </svg>
                      {applicant.selected_package_id ? (
                        packages.length > 0 ? (
                          `${calculatePendingTests(applicant, packages)} Pending`
                        ) : (
                          'Loading...'
                        )
                      ) : (
                        'No package selected'
                      )}
                    </div>
                  </td>
                  <td>
                    <div className={styles.actions}>
                      <button 
                        className={styles.actionButton}
                        onClick={() => router.push(`/file-insights/${applicant.id}`)}
                        title="View Document Insights"
                      >
                        <svg 
                          className={styles.documentIcon}
                          viewBox="0 0 24 24" 
                          fill="none" 
                          xmlns="http://www.w3.org/2000/svg"
                        >
                          <path 
                            d="M7 18H17V16H7V18ZM7 14H17V12H7V14ZM7 10H17V8H7V10ZM5 22C4.45 22 3.979 21.804 3.587 21.412C3.195 21.02 2.999 20.549 3 20V4C3 3.45 3.196 2.979 3.588 2.587C3.98 2.195 4.451 1.999 5 2H19C19.55 2 20.021 2.196 20.413 2.588C20.805 2.98 21.001 3.451 21 4V20C21 20.55 20.804 21.021 20.412 21.413C20.02 21.805 19.549 22.001 19 22H5Z" 
                            fill="currentColor"
                          />
                        </svg>
                      </button>
                      <button 
                        className={styles.actionButton}
                        onClick={() => router.push(`/applicant-overview/${applicant.id}`)}
                        title="View Applicant Overview"
                      >
                        <svg 
                          className={styles.documentIcon}
                          viewBox="0 0 24 24" 
                          fill="none" 
                          xmlns="http://www.w3.org/2000/svg"
                        >
                          <path 
                            d="M3 17.25V21H6.75L17.81 9.94L14.06 6.19L3 17.25ZM20.71 7.04C21.1 6.65 21.1 6.02 20.71 5.63L18.37 3.29C17.98 2.9 17.35 2.9 16.96 3.29L15.13 5.12L18.88 8.87L20.71 7.04Z" 
                            fill="currentColor"
                          />
                        </svg>
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 