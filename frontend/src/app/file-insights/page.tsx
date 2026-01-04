'use client';

import { useState, useEffect } from 'react';
import styles from './file-insights.module.css';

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
  file_path: string;
  file_type: string;
  test_types: string[];
  summary: string | null;
  abnormalities: string | null;
  risk_factors: string | null;
  table_data: Record<string, TestResult[]> | null;
  upload_date: string;
}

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

export default function FileInsights({ applicantId, documentId }: { applicantId: number; documentId: number }) {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selectedDocument, setSelectedDocument] = useState<Document | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [applicantPackage, setApplicantPackage] = useState<MedicalPackage | null>(null);
  const [documentLoadError, setDocumentLoadError] = useState<Record<number, boolean>>({});
  const [uploadingZip, setUploadingZip] = useState(false);

  useEffect(() => {
    fetchDocuments();
    fetchApplicantPackage();
  }, [applicantId]);

  const fetchApplicantPackage = async () => {
    try {
      // First get all packages
      const packagesResponse = await fetch('http://localhost:8085/api/v1/medical-packages');
      if (!packagesResponse.ok) throw new Error('Failed to fetch packages');
      const packages = await packagesResponse.json();

      // Then get the applicant
      const applicantResponse = await fetch(`http://localhost:8085/api/v1/applicants/${applicantId}`);
      if (!applicantResponse.ok) throw new Error('Failed to fetch applicant');
      const applicant = await applicantResponse.json();

      if (!applicant.selected_package_id) {
        setApplicantPackage(null);
        return;
      }

      // Find the selected package from the list
      const selectedPackage = packages.find((pkg: MedicalPackage) => pkg.id === applicant.selected_package_id);
      if (!selectedPackage) {
        throw new Error('Selected package not found');
      }

      setApplicantPackage(selectedPackage);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    }
  };

  const fetchDocuments = async () => {
    try {
      setLoading(true);
      const response = await fetch(`http://localhost:8085/api/v1/documents/applicant/${applicantId}`);
      if (!response.ok) {
        throw new Error('Failed to fetch documents');
      }
      const data = await response.json();
      setDocuments(data);
      
      if (documentId) {
        const selectedDoc = data.find((doc: Document) => doc.id === documentId);
        if (selectedDoc) {
          setSelectedDocument(selectedDoc);
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (testName: string, file: File) => {
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('test_type', testName);

      const response = await fetch(`http://localhost:8085/api/v1/documents/${applicantId}/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to upload document');
      }

      // Refresh documents list after successful upload
      fetchDocuments();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload document');
    }
  };

  const handleBatchUpload = async (file: File) => {
    try {
      setUploadingZip(true);
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(`http://localhost:8085/api/v1/documents/${applicantId}/upload-zip`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to upload zip file');
      }

      // Refresh documents list after successful upload
      await fetchDocuments();
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload zip file');
    } finally {
      setUploadingZip(false);
    }
  };

  const checkDocumentExists = async (docId: number) => {
    try {
      const response = await fetch(`http://localhost:8085/api/v1/documents/${docId}/content`);
      if (!response.ok) {
        setDocumentLoadError(prev => ({ ...prev, [docId]: true }));
        return false;
      }
      return true;
    } catch (err) {
      setDocumentLoadError(prev => ({ ...prev, [docId]: true }));
      return false;
    }
  };

  useEffect(() => {
    if (selectedDocument) {
      checkDocumentExists(selectedDocument.id);
    }
  }, [selectedDocument]);

  return (
    <div className={styles.container}>
      {/* Document Type Tabs (15%) */}
      <div className={styles.documentTabs}>
        <h2>Required Tests</h2>
        {loading ? (
          <div className={styles.loading}>Loading documents...</div>
        ) : error ? (
          <div className={styles.error}>{error}</div>
        ) : !applicantPackage ? (
          <div className={styles.error}>No package selected for this applicant</div>
        ) : (
          <>
            <div className={styles.batchUploadContainer}>
              <input
                type="file"
                id="batch-upload"
                className={styles.fileInput}
                accept=".zip"
                onChange={(e) => {
                  const file = e.target.files?.[0];
                  if (file) {
                    handleBatchUpload(file);
                  }
                }}
                disabled={uploadingZip}
              />
              <label htmlFor="batch-upload" className={`${styles.batchUploadButton} ${uploadingZip ? styles.uploading : ''}`}>
                {uploadingZip ? 'Processing...' : 'Batch Upload (ZIP)'}
              </label>
              <p className={styles.batchUploadHint}>
                Upload a ZIP file containing multiple medical test documents
              </p>
            </div>
            <div className={styles.tabList}>
              {applicantPackage.medical_tests.test_name.map((testName) => {
                const uploadedDoc = documents.find(doc => 
                  doc.test_types.includes(testName)
                );

                return (
                  <div key={testName} className={styles.testItem}>
                    <div className={styles.testInfo}>
                      <span className={styles.testName}>{testName}</span>
                      {uploadedDoc && !documentLoadError[uploadedDoc.id] && (
                        <button
                          className={`${styles.tabButton} ${selectedDocument?.id === uploadedDoc.id ? styles.active : ''}`}
                          onClick={() => setSelectedDocument(uploadedDoc)}
                        >
                          View Document
                        </button>
                      )}
                      {uploadedDoc && documentLoadError[uploadedDoc.id] && (
                        <div className={styles.uploadContainer}>
                          <input
                            type="file"
                            id={`upload-${testName}`}
                            className={styles.fileInput}
                            accept=".pdf,image/*"
                            onChange={(e) => {
                              const file = e.target.files?.[0];
                              if (file) {
                                handleFileUpload(testName, file);
                              }
                            }}
                          />
                          <label htmlFor={`upload-${testName}`} className={styles.uploadButton}>
                            Re-upload Document
                          </label>
                        </div>
                      )}
                    </div>
                    {!uploadedDoc && (
                      <div className={styles.uploadContainer}>
                        <input
                          type="file"
                          id={`upload-${testName}`}
                          className={styles.fileInput}
                          accept=".pdf,image/*"
                          onChange={(e) => {
                            const file = e.target.files?.[0];
                            if (file) {
                              handleFileUpload(testName, file);
                            }
                          }}
                        />
                        <label htmlFor={`upload-${testName}`} className={styles.uploadButton}>
                          Upload
                        </label>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </>
        )}
      </div>

      {/* Document Viewer (25%) */}
      <div className={styles.documentViewer}>
        <h2>Document Preview</h2>
        {selectedDocument ? (
          <div className={styles.documentPreviewContainer}>
            {documentLoadError[selectedDocument.id] ? (
              <div className={styles.error}>
                Document file is missing. Please re-upload the document.
              </div>
            ) : selectedDocument.file_type.startsWith('image/') ? (
              <img 
                src={`http://localhost:8085/api/v1/documents/${selectedDocument.id}/content`}
                alt={selectedDocument.file_name}
                className={styles.documentImage}
                onError={() => setDocumentLoadError(prev => ({ ...prev, [selectedDocument.id]: true }))}
              />
            ) : selectedDocument.file_type === 'application/pdf' ? (
              <object
                data={`http://localhost:8085/api/v1/documents/${selectedDocument.id}/content`}
                type="application/pdf"
                className={styles.documentFrame}
              >
                <div className={styles.error}>
                  Unable to display PDF. <a href={`http://localhost:8085/api/v1/documents/${selectedDocument.id}/content`} target="_blank" rel="noopener noreferrer">Download PDF</a>
                </div>
              </object>
            ) : (
              <div className={styles.error}>
                This file type cannot be previewed. <a href={`http://localhost:8085/api/v1/documents/${selectedDocument.id}/content`} target="_blank" rel="noopener noreferrer">Download file</a>
              </div>
            )}
          </div>
        ) : (
          <div className={styles.noDocument}>
            Select a document to view
          </div>
        )}
      </div>

      {/* Document Insights (60%) */}
      <div className={styles.documentInsights}>
        <h2>Document Insights</h2>
        {selectedDocument ? (
          <div className={styles.insightsContent}>
            <section className={styles.section}>
              <h3>Summary</h3>
              <p>{selectedDocument.summary || 'No summary available'}</p>
            </section>

            <section className={styles.section}>
              <h3>Abnormalities</h3>
              {selectedDocument.abnormalities ? (
                <ul className={styles.list}>
                  {selectedDocument.abnormalities.split('|').map((item, index) => (
                    <li key={index}>{item.trim()}</li>
                  ))}
                </ul>
              ) : (
                <p>No abnormalities detected</p>
              )}
            </section>

            <section className={styles.section}>
              <h3>Risk Factors</h3>
              {selectedDocument.risk_factors ? (
                <ul className={styles.list}>
                  {selectedDocument.risk_factors.split('|').map((item, index) => (
                    <li key={index}>{item.trim()}</li>
                  ))}
                </ul>
              ) : (
                <p>No risk factors identified</p>
              )}
            </section>

            {selectedDocument.table_data && (
              <section className={styles.section}>
                <h3>Test Results</h3>
                <div className={styles.tableData}>
                  {Object.entries(selectedDocument.table_data).map(([category, tests]) => (
                    <div key={category}>
                      <h4 className={styles.testCategory}>{category}</h4>
                      <table className={styles.testTable}>
                        <thead>
                          <tr>
                            <th>PARAMETER</th>
                            <th>VALUE</th>
                            <th>UNIT</th>
                            <th>NORMAL RANGE</th>
                            <th>STATUS</th>
                          </tr>
                        </thead>
                        <tbody>
                          {tests.map((test: TestResult, index: number) => (
                            <tr 
                              key={index}
                              className={test.is_within_range ? styles.normalRow : styles.abnormalRow}
                            >
                              <td>{test.parameter}</td>
                              <td>{test.value}</td>
                              <td>{test.unit}</td>
                              <td>{test.normal_range}</td>
                              <td className={test.is_within_range ? styles.statusNormal : styles.statusAbnormal}>
                                {test.is_within_range ? 'Normal' : 'Abnormal'}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ))}
                </div>
              </section>
            )}

            <section className={styles.section}>
              <h3>Document Details</h3>
              <div className={styles.details}>
                <p><strong>File Name:</strong> {selectedDocument.file_name}</p>
                <p><strong>Document Type:</strong> {selectedDocument.test_types?.[0] || 'Unknown'}</p>
                <p><strong>Upload Date:</strong> {new Date(selectedDocument.upload_date).toLocaleString()}</p>
              </div>
            </section>
          </div>
        ) : (
          <div className={styles.noDocument}>
            Select a document to view insights
          </div>
        )}
      </div>
    </div>
  );
} 