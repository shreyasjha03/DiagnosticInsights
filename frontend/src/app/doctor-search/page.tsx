'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';

interface DoctorRecommendation {
  Full_Name: string;
  Years_of_Experience: number | null;
  Consultation_Fees: number | null;
  Hospital_or_Clinic_Name: string;
  Hospital_or_Clinic_Address: string;
}

interface DoctorRecommendationsResponse {
  recommendations?: DoctorRecommendation[];
  doctors?: DoctorRecommendation[];
  system_note?: string;
  is_fallback?: boolean;
  error?: string;
}

export default function DoctorSearch() {
  const [location, setLocation] = useState('');
  const [doctorType, setDoctorType] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [recommendations, setRecommendations] = useState<DoctorRecommendationsResponse | null>(null);
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setRecommendations(null);

    try {
      const response = await fetch('http://localhost:8085/api/v1/doctors/recommendations', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          location: location,
          doctor_required: doctorType,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get doctor recommendations');
      }

      const data = await response.json();
      console.log("Doctor recommendations response:", data);
      setRecommendations(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  // Fetch specialties from the backend
  const [specialties, setSpecialties] = useState<string[]>([]);
  const [specialtiesLoading, setSpecialtiesLoading] = useState(true);

  useEffect(() => {
    const fetchSpecialties = async () => {
      try {
        const response = await fetch('http://localhost:8085/api/v1/doctors/specialties');
        if (response.ok) {
          const data = await response.json();
          setSpecialties(data);
        }
      } catch (error) {
        console.error('Failed to fetch specialties:', error);
      } finally {
        setSpecialtiesLoading(false);
      }
    };

    fetchSpecialties();
  }, []);

  // Get the doctors array from either format of response
  const getDoctors = () => {
    if (!recommendations) return [];
    if (recommendations.recommendations) return recommendations.recommendations;
    if (recommendations.doctors) return recommendations.doctors;
    return [];
  };

  // Helper function to get experience level badge
  const getExperienceLevel = (years: number | null) => {
    if (!years) return { label: 'Unknown Experience', color: 'gray' };
    if (years < 5) return { label: 'Early Career', color: '#4caf50' };
    if (years < 10) return { label: 'Experienced', color: '#2196f3' };
    if (years < 20) return { label: 'Highly Experienced', color: '#ff9800' };
    return { label: 'Expert', color: '#f44336' };
  };

  // Generate random rating between 3.5 and 5.0 for demo purposes
  const getRandomRating = () => {
    return (Math.random() * 1.5 + 3.5).toFixed(1);
  };

  return (
    <div className="container">
      <div className="background-glow">
        <div className="glow-1"></div>
        <div className="glow-2"></div>
      </div>
      
      <header className="header">
        <h1 className="title">Doctor Search</h1>
      </header>

      <div className="content-wrapper">
        <div className="card-container">
          <div className="search-container">
            <h2 className="search-title">Find Specialists Near You</h2>
            <form onSubmit={handleSubmit} className="search-form">
              <div className="form-group">
                <label htmlFor="location" className="form-label">Location</label>
                <input
                  type="text"
                  id="location"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  required
                  placeholder="Enter city or area"
                  className="form-input"
                />
              </div>

              <div className="form-group">
                <label htmlFor="doctorType" className="form-label">Specialist Type</label>
                <select
                  id="doctorType"
                  value={doctorType}
                  onChange={(e) => setDoctorType(e.target.value)}
                  required
                  className="form-input"
                >
                  <option value="">Select a specialist</option>
                  {specialties.map((specialty) => (
                    <option key={specialty} value={specialty}>
                      {specialty}
                    </option>
                  ))}
                  {specialtiesLoading && <option value="" disabled>Loading specialties...</option>}
                </select>
              </div>

              <button type="submit" className="search-button" disabled={loading}>
                {loading ? 'Searching...' : 'Find Doctors'}
              </button>
            </form>
          </div>
        </div>

        {error && (
          <div className="error-message">
            <p>{error}</p>
          </div>
        )}

        {recommendations && recommendations.error && (
          <div className="error-message">
            <p>{recommendations.error}</p>
          </div>
        )}

        {recommendations && !recommendations.error && (
          <div className="results-container">
            {recommendations.system_note && (
              <div className="system-note">
                <p>{recommendations.system_note}</p>
              </div>
            )}

            {recommendations.is_fallback && (
              <div className="fallback-note">
                <p>Using fallback recommendations due to API limitations.</p>
              </div>
            )}

            <h3 className="results-title">Top Recommended {doctorType}s in {location}</h3>
            <p className="results-subtitle">We found {getDoctors().length} doctors matching your criteria</p>
            
            {getDoctors().length === 0 ? (
              <div className="no-results">
                <div className="no-results-icon">🔍</div>
                <p>No doctors found matching your criteria. Try a different location or specialty.</p>
              </div>
            ) : (
              <div className="doctor-list">
                {getDoctors().map((doctor, index) => {
                  const experienceLevel = getExperienceLevel(doctor.Years_of_Experience);
                  const rating = getRandomRating();
                  
                  return (
                    <div key={index} className="doctor-card">
                      <div className="doctor-header">
                        <div className="doctor-avatar">{doctor.Full_Name.charAt(0)}</div>
                        <div className="doctor-title">
                          <h4>{doctor.Full_Name}</h4>
                          <div className="doctor-rating">
                            <span className="stars">{'★'.repeat(Math.floor(parseFloat(rating)))}{'☆'.repeat(5 - Math.floor(parseFloat(rating)))}</span>
                            <span className="rating-value">{rating}</span>
                          </div>
                        </div>
                      </div>
                      
                      <div className="doctor-experience">
                        <span className="experience-badge" style={{ backgroundColor: experienceLevel.color }}>
                          {experienceLevel.label}
                        </span>
                        {doctor.Years_of_Experience && (
                          <span className="experience-years">{doctor.Years_of_Experience} years experience</span>
                        )}
                      </div>
                      
                      <div className="doctor-hospital">
                        <h5>Practice Location</h5>
                        <p><strong>{doctor.Hospital_or_Clinic_Name}</strong></p>
                        <p>{doctor.Hospital_or_Clinic_Address}</p>
                      </div>
                      
                      {doctor.Consultation_Fees && (
                        <div className="doctor-fees">
                          <span className="fees-label">Consultation Fee:</span>
                          <span className="fees-value">₹{doctor.Consultation_Fees}</span>
                        </div>
                      )}
                      
                      <button className="book-button">Book Appointment</button>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}
      </div>

      <style jsx>{`
        .container {
          min-height: 100vh;
          padding: 2rem;
          max-width: 1400px;
          margin: 0 auto;
          position: relative;
          font-family: var(--font-sans);
          display: flex;
          flex-direction: column;
        }
        
        .background-glow {
          position: absolute;
          inset: 0;
          z-index: 0;
          overflow: hidden;
        }
        
        .glow-1 {
          position: absolute;
          top: 5rem;
          left: 5rem;
          width: 18rem;
          height: 18rem;
          background: rgba(59, 130, 246, 0.1);
          border-radius: 50%;
          filter: blur(64px);
        }
        
        .glow-2 {
          position: absolute;
          bottom: 5rem;
          right: 5rem;
          width: 24rem;
          height: 24rem;
          background: rgba(59, 130, 246, 0.1);
          border-radius: 50%;
          filter: blur(64px);
        }
        
        .header {
          margin-top: 2rem;
          margin-bottom: 2rem;
          border-bottom: 1px solid var(--border-color);
          padding-bottom: 1rem;
          position: relative;
          z-index: 1;
          text-align: center;
        }
        
        .header-content {
          display: flex;
          justify-content: center;
          align-items: center;
        }
        
        .title {
          color: var(--primary-blue);
          font-size: 2rem;
          font-weight: 600;
          background: linear-gradient(to right, var(--primary-blue), #60A5FA);
          -webkit-background-clip: text;
          background-clip: text;
          color: transparent;
        }
        
        .content-wrapper {
          display: flex;
          flex-direction: column;
          gap: 2rem;
          position: relative;
          z-index: 1;
          flex: 1;
        }

        .card-container {
          display: flex;
          justify-content: center;
          width: 100%;
          margin: 0 auto;
        }
        
        .search-container {
          background: var(--bg-card);
          padding: 2rem;
          border-radius: 1rem;
          box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
          border: 1px solid var(--border-color);
          backdrop-filter: blur(8px);
          width: 100%;
          max-width: 500px;
        }
        
        .search-title {
          font-size: 1.5rem;
          margin-bottom: 1.5rem;
          font-weight: 600;
          color: white;
          text-align: center;
        }
        
        .search-form {
          display: flex;
          flex-direction: column;
          gap: 1.25rem;
        }
        
        .form-group {
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
        }
        
        .form-label {
          font-size: 0.875rem;
          color: var(--text-gray);
        }
        
        .form-input {
          width: 100%;
          padding: 0.75rem 1rem;
          background: var(--bg-dark);
          border: 1px solid var(--border-color);
          border-radius: 0.5rem;
          color: white;
          font-size: 1rem;
          transition: all 0.2s ease;
        }
        
        .form-input:focus {
          outline: none;
          border-color: var(--primary-blue);
          box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
        }
        
        .form-input::placeholder {
          color: var(--text-gray);
          opacity: 0.7;
        }
        
        .search-button {
          background: var(--primary-blue);
          color: white;
          border: none;
          padding: 0.75rem 1rem;
          border-radius: 0.5rem;
          font-weight: 500;
          cursor: pointer;
          transition: all 0.2s ease;
          margin-top: 0.5rem;
        }
        
        .search-button:hover {
          background: #2563EB;
          transform: scale(1.02);
          box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
        }
        
        .search-button:disabled {
          background: rgba(59, 130, 246, 0.5);
          cursor: not-allowed;
          transform: none;
          box-shadow: none;
        }
        
        .error-message {
          background: rgba(239, 68, 68, 0.1);
          color: #EF4444;
          padding: 1rem;
          border-radius: 0.5rem;
          font-size: 0.875rem;
          animation: fadeIn 0.3s ease-out;
          border-left: 4px solid #EF4444;
          max-width: 800px;
          margin: 0 auto;
          width: 100%;
        }
        
        .results-container {
          background: var(--bg-card);
          padding: 2rem;
          border-radius: 1rem;
          box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
          animation: fadeIn 0.5s ease-out;
          border: 1px solid var(--border-color);
          max-width: 1200px;
          margin: 0 auto;
          width: 100%;
        }
        
        .results-title {
          font-size: 1.25rem;
          margin-bottom: 0.5rem;
          color: white;
          font-weight: 600;
        }
        
        .results-subtitle {
          color: var(--text-gray);
          margin-bottom: 1.5rem;
          font-size: 0.875rem;
        }
        
        .system-note,
        .fallback-note {
          padding: 1rem;
          margin-bottom: 1.5rem;
          border-radius: 0.5rem;
          font-style: italic;
          font-size: 0.875rem;
        }
        
        .system-note {
          background-color: rgba(59, 130, 246, 0.1);
          border-left: 4px solid var(--primary-blue);
          color: #60A5FA;
        }
        
        .fallback-note {
          background-color: rgba(251, 191, 36, 0.1);
          border-left: 4px solid #FCD34D;
          color: #FBBF24;
        }
        
        .no-results {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          padding: 3rem 0;
          text-align: center;
          color: var(--text-gray);
        }
        
        .no-results-icon {
          font-size: 3rem;
          margin-bottom: 1rem;
        }
        
        .doctor-list {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
          gap: 1.5rem;
          margin-top: 1.5rem;
        }
        
        .doctor-card {
          border: 1px solid var(--border-color);
          border-radius: 0.75rem;
          padding: 1.5rem;
          background-color: rgba(26, 34, 52, 0.5);
          box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
          transition: transform 0.2s, box-shadow 0.2s;
          display: flex;
          flex-direction: column;
          gap: 1rem;
          height: 100%;
        }
        
        .doctor-card:hover {
          transform: translateY(-5px);
          box-shadow: 0 8px 15px rgba(0, 0, 0, 0.2);
          border-color: rgba(59, 130, 246, 0.3);
        }
        
        .doctor-header {
          display: flex;
          align-items: center;
          gap: 1rem;
        }
        
        .doctor-avatar {
          width: 3rem;
          height: 3rem;
          border-radius: 50%;
          background-color: var(--primary-blue);
          color: white;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 1.5rem;
          font-weight: 600;
        }
        
        .doctor-title {
          flex: 1;
        }
        
        .doctor-title h4 {
          margin: 0 0 0.25rem 0;
          color: white;
          font-size: 1.125rem;
          font-weight: 600;
        }
        
        .doctor-rating {
          display: flex;
          align-items: center;
          gap: 0.25rem;
        }
        
        .stars {
          color: #FBBF24;
          letter-spacing: -1px;
        }
        
        .rating-value {
          color: var(--text-gray);
          font-weight: 600;
          font-size: 0.875rem;
        }
        
        .doctor-experience {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          flex-wrap: wrap;
        }
        
        .experience-badge {
          padding: 0.25rem 0.5rem;
          border-radius: 1rem;
          color: white;
          font-size: 0.75rem;
          font-weight: 600;
          text-transform: uppercase;
        }
        
        .experience-years {
          color: var(--text-gray);
          font-size: 0.875rem;
        }
        
        .doctor-hospital {
          display: flex;
          flex-direction: column;
          gap: 0.25rem;
        }
        
        .doctor-hospital h5 {
          color: var(--text-gray);
          font-size: 0.875rem;
          margin-bottom: 0.25rem;
          font-weight: 500;
        }
        
        .doctor-hospital p {
          color: white;
          font-size: 0.875rem;
        }
        
        .doctor-fees {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 0.75rem;
          background: rgba(0, 0, 0, 0.2);
          border-radius: 0.5rem;
          margin-top: 0.5rem;
        }
        
        .fees-label {
          color: var(--text-gray);
          font-size: 0.875rem;
        }
        
        .fees-value {
          color: var(--primary-blue);
          font-weight: 600;
          font-size: 1rem;
        }
        
        .book-button {
          background: transparent;
          color: var(--primary-blue);
          border: 1px solid var(--primary-blue);
          padding: 0.75rem;
          border-radius: 0.5rem;
          font-weight: 500;
          cursor: pointer;
          transition: all 0.2s ease;
          margin-top: auto;
          font-size: 0.875rem;
        }
        
        .book-button:hover {
          background: var(--primary-blue);
          color: white;
          transform: scale(1.02);
        }
        
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(-10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        @media (max-width: 768px) {
          .container {
            padding: 1rem;
          }
          
          .title {
            font-size: 1.5rem;
          }
          
          .card-container {
            padding: 0;
          }
          
          .doctor-list {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
} 