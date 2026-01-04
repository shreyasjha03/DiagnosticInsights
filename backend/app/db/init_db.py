import logging
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.medical_package import MedicalPackage
from app.models.ai_prompt import AIPrompt

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db() -> None:
    db = SessionLocal()
    try:
        # Create medical packages
        # create_medical_packages(db)
        
        # Create AI prompts
        create_ai_prompts(db)
        
        logger.info("Database initialized successfully")
    finally:
        db.close()

def create_medical_packages(db: Session) -> None:
    # Check if we already have packages
    existing_packages = db.query(MedicalPackage).count()
    if existing_packages > 0:
        logger.info("Medical packages already exist, skipping creation")
        return
    
    packages = [
        MedicalPackage(
            name="Basic Health Check",
            description="Basic health check for young adults",
            min_age=18,
            max_age=35,
            medical_tests=["Blood Test", "Urine Test", "Physical Examination"]
        ),
        MedicalPackage(
            name="Standard Health Check",
            description="Standard health check for middle-aged adults",
            min_age=36,
            max_age=45,
            medical_tests=["Blood Test", "Urine Test", "Physical Examination", "ECG", "Chest X-Ray"]
        ),
        MedicalPackage(
            name="Comprehensive Health Check",
            description="Comprehensive health check for older adults",
            min_age=46,
            max_age=60,
            medical_tests=["Blood Test", "Urine Test", "Physical Examination", "ECG", "Chest X-Ray", "Lipid Profile", "Liver Function Test"]
        ),
        MedicalPackage(
            name="Senior Health Check",
            description="Complete health check for seniors",
            min_age=61,
            max_age=120,
            medical_tests=["Blood Test", "Urine Test", "Physical Examination", "ECG", "Chest X-Ray", "Lipid Profile", "Liver Function Test", "Kidney Function Test", "Bone Density Test"]
        ),
    ]
    
    for package in packages:
        db.add(package)
    
    db.commit()
    logger.info(f"Created {len(packages)} medical packages")

def create_ai_prompts(db: Session) -> None:
    # Check if we already have prompts
    existing_prompts = db.query(AIPrompt).count()
    if existing_prompts > 0:
        logger.info("AI prompts already exist, skipping creation")
        return
    
    prompts = [
        AIPrompt(
            name="document_analysis",
            prompt_text="""Analyze the following medical document and provide:
1. Identify all medical tests present in the document. Map any variations to these standard test types:
   - MER (Medical Examination Report)
   - URINE_ROUTINE (includes RUA, CUE, Urine Analysis)
   - FBS (Fasting Blood Sugar)
   - HBA1C (Glycated Hemoglobin)
   - CHOLESTEROL (Total Cholesterol)
   - GGT (Gamma-Glutamyl Transferase)
   - CREATININE (Serum/Ser. Creatinine)
   - SGOT
   - SGPT
   - HDL
   - ECG (Electrocardiogram)
   - CBC (Complete Blood Count)
   - CBC_ESR (CBC with ESR)
   - BILIRUBIN (Total Bilirubin)
   - HBSAG (Hepatitis B Surface Antigen)
   - HIV
   - HCV (Anti HCV Antibody)
   - TMT (Treadmill Test)
   - ECHO_2D (2D Echocardiography)
   - PFT (Pulmonary Function Test)
   - USG_ABDOMEN (USG Whole Abdomen/USG abdomen)
   - CEA
   - HOMOCYSTEINE (Serum Homocysteine)
   - PAP_SMEAR
   - PSA (Prostate Specific Antigen)
   - LIPID_PROFILE
   - LIVER_FUNCTION (Liver Function Test)
   - RENAL_FUNCTION (Renal/Kidney Function Test)
   - CHEST_XRAY

2. A summary of the findings
3. Any abnormalities detected
4. Risk factors for underwriting
5. For each test that contains tabular data:
   - Extract all measured parameters
   - Include their values, units, and normal ranges
   - Determine if each value is within the normal range""",
            description="Prompt for analyzing individual medical documents",
            version="1.0"
        ),
        AIPrompt(
            name="folder_analysis",
            prompt_text="""You are an experienced medical underwriter. Based on the medical documents analysis, provide underwriting insights.

Medical Test Mapping:
When analyzing required vs completed tests, use these standard test names:
MER, URINE_ROUTINE (includes RUA/CUE), FBS, HBA1C, CHOLESTEROL, GGT, CREATININE, SGOT, SGPT, HDL, ECG, CBC, CBC_ESR, BILIRUBIN, HBSAG, HIV, HCV, TMT, ECHO_2D, PFT, USG_ABDOMEN, CEA, HOMOCYSTEINE, PAP_SMEAR, PSA, LIPID_PROFILE, LIVER_FUNCTION, RENAL_FUNCTION, CHEST_XRAY

Note: 
- "Liver function test" includes SGOT, SGPT, GGT, and BILIRUBIN
- "Urine Routine Analysis/RUA/CUE" should be mapped to URINE_ROUTINE
- "USG Whole Abdomen/USG abdomen" should be mapped to USG_ABDOMEN
- "CBC with ESR" should be mapped to CBC_ESR

Applicant Profile:
- Age: {age}
- Gender: {gender}
- Adverse Medical History: {adverse_medical_history}

Medical Test Status:
- Required Tests: {required_tests}
- Completed Tests: {completed_tests}

Document Findings:
- Abnormalities: {abnormalities}
- Risk Factors: {risk_factors}
- Test Summaries: {summaries}

Provide your analysis in exactly three sections marked with === like this:

===UNDERWRITER_COMMENTS===
[Your detailed analysis of the medical findings, their implications, and any concerns]

===RISK_ASSESSMENT===
[Your evaluation of the overall risk level based on completed tests and findings]

===RECOMMENDATION===
[Your clear next steps and recommendation for application processing]""",
            description="Prompt for analyzing a folder of medical documents",
            version="1.0"
        )
    ]
    
    for prompt in prompts:
        db.add(prompt)
    
    db.commit()
    logger.info(f"Created {len(prompts)} AI prompts")

if __name__ == "__main__":
    logger.info("Initializing the database")
    init_db() 