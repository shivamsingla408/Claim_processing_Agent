# Autonomous Insurance Claims Processing Agent

An intelligent system for automated processing of First Notice of Loss (FNOL) documents in the insurance industry. This agent extracts key information, validates data completeness, detects fraud indicators, and routes claims to appropriate workflows based on configurable business rules.

## 🎯 Features

- **Automated Field Extraction**: Extracts 20+ key fields from FNOL documents including policy information, incident details, involved parties, and asset information
- **Data Validation**: Identifies missing or incomplete mandatory fields
- **Intelligent Routing**: Classifies and routes claims based on:
  - Estimated damage amount (Fast-track for < $25,000)
  - Missing fields (Manual review)
  - Fraud indicators (Investigation queue)
  - Injury claims (Specialist queue)
- **Fraud Detection**: Scans incident descriptions for suspicious keywords
- **Structured Output**: Generates JSON reports with extraction results, missing fields, routing decisions, and reasoning

## 📋 Sample Processing Results

The system successfully processed 5 different FNOL scenarios:

| Scenario | Policy # | Damage | Route | Reason |
|----------|----------|--------|-------|--------|
| Minor Parking Lot | AUTO-2024-78945 | $2,850 | **Fast-Track** | Below $25K threshold |
| Missing Info | AUTO-2024-65432 | $18,500 | **Manual Review** | Missing claim type |
| Suspicious Theft | AUTO-2024-99887 | $67,500 | **Investigation** | Fraud indicators detected |
| Injury Accident | AUTO-2024-44556 | $15,200 | **Specialist Queue** | Bodily injury claim |
| High-Value Collision | AUTO-2024-12389 | $38,750 | **Standard Processing** | Above threshold |

## 🚀 Quick Start

### Prerequisites

```bash
Python 3.8 or higher
```

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd insurance-claims-agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Usage

#### Process All Sample Documents
```bash
python process_fnol.py
```

#### Process a Single Document
```bash
python process_fnol.py path/to/fnol_document.txt
```

#### Use as a Library
```python
from claims_agent import ClaimsProcessingAgent

agent = ClaimsProcessingAgent()
result = agent.process_file("fnol_document.txt")
print(result)
```

## 📂 Project Structure

```
insurance-claims-agent/
│
├── claims_agent.py           # Core processing agent
├── process_fnol.py           # Main script for batch processing
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
├── sample_fnol_1.txt         # Sample: Fast-track scenario
├── sample_fnol_2.txt         # Sample: Missing fields scenario
├── sample_fnol_3.txt         # Sample: Fraud investigation scenario
├── sample_fnol_4.txt         # Sample: Injury specialist scenario
├── sample_fnol_5.txt         # Sample: High-value standard processing
│
└── outputs/                  # Generated results (created on first run)
    ├── sample_fnol_1_result.json
    ├── sample_fnol_2_result.json
    ├── sample_fnol_3_result.json
    ├── sample_fnol_4_result.json
    ├── sample_fnol_5_result.json
    └── processing_summary.json
```

## 🔍 Extracted Fields

The agent extracts the following fields from FNOL documents:

### Policy Information
- Policy Number
- Policyholder Name
- Effective Date
- Expiry Date

### Incident Information
- Incident Date
- Incident Time
- Incident Location
- Incident Description

### Involved Parties
- Claimant Name
- Claimant Phone
- Claimant Email
- Third Party Name
- Third Party Contact

### Asset Details
- Asset Type (Vehicle make/model)
- Asset ID (VIN)
- Estimated Damage

### Other Mandatory Fields
- Claim Type
- Attachments
- Initial Estimate

## ⚙️ Routing Rules

The system applies the following business rules for claim routing:

1. **Fast-Track** (Estimated damage < $25,000)
   - Expedited processing for low-value claims
   - Minimal documentation review

2. **Manual Review** (Missing mandatory fields)
   - Human intervention required
   - Data completion needed before processing

3. **Investigation Queue** (Fraud indicators detected)
   - Keywords: fraud, fraudulent, inconsistent, staged, suspicious, etc.
   - Requires special investigation unit review

4. **Specialist Queue** (Bodily injury claims)
   - Claim types containing: injury, bodily, medical
   - Routed to medical claims specialists

5. **Standard Processing** (Default)
   - High-value claims (≥ $25,000)
   - Complete documentation
   - Regular processing workflow

## 📊 Output Format

Each processed claim generates a JSON output:

```json
{
  "extractedFields": {
    "policy_number": "AUTO-2024-78945",
    "policyholder_name": "Sarah Johnson",
    "incident_date": "03/22/2024",
    "incident_location": "456 Oak Avenue, Chicago, IL 60614",
    "estimated_damage": 2850.0,
    "claim_type": "Property Damage",
    ...
  },
  "missingFields": [],
  "recommendedRoute": "Fast-Track",
  "reasoning": "Estimated damage $2,850.00 is below $25,000 threshold"
}
```

## 🛠️ Technical Approach

### 1. Field Extraction
- **Regex Pattern Matching**: Robust patterns handle variations in field labels and formats
- **Multi-format Support**: Processes TXT and PDF files (with PyPDF2)
- **Flexible Parsing**: Tolerates inconsistent formatting and missing fields

### 2. Validation Logic
- **Mandatory Field Check**: Validates against predefined list of required fields
- **Data Type Conversion**: Converts currency strings to floats for calculations
- **Null Handling**: Gracefully handles missing or incomplete data

### 3. Classification Engine
- **Rule-Based System**: Hierarchical rules with priority ordering
- **Keyword Detection**: Case-insensitive fraud keyword matching
- **Multi-criteria Evaluation**: Considers damage amount, field completeness, and claim type

### 4. Output Generation
- **Structured JSON**: Machine-readable format for downstream systems
- **Human-Readable Reasoning**: Explains routing decisions
- **Batch Processing**: Generates summary reports for multiple claims

## 🔧 Customization

### Modify Routing Thresholds

Edit `claims_agent.py`:

```python
# Change fast-track threshold (default: $25,000)
FAST_TRACK_THRESHOLD = 30000

# Add fraud keywords
FRAUD_KEYWORDS = ['fraud', 'suspicious', 'your-custom-keyword']
```

### Add New Fields

Update the extraction logic in `extract_fields()`:

```python
# Example: Extract witness information
witness_match = re.search(r'Witness[:;\s]*([^\n]+)', text, re.IGNORECASE)
if witness_match:
    extracted['witness_name'] = witness_match.group(1).strip()
```

### Customize Routing Rules

Modify `classify_and_route()`:

```python
# Example: Add VIP policyholder fast-track
if 'VIP' in self.extracted_data.get('policyholder_name', ''):
    route = "VIP Fast-Track"
    reasons.append("VIP policyholder detected")
```

## 🧪 Testing

Run the agent on sample documents:

```bash
python process_fnol.py
```

Expected output:
- 5 individual JSON result files
- 1 processing summary JSON
- Console display of routing decisions

## 📝 Future Enhancements

Potential improvements for production deployment:

1. **Machine Learning Integration**
   - Train ML models for fraud detection
   - Automatic field extraction using NER (Named Entity Recognition)
   - Claim severity prediction

2. **API Development**
   - RESTful API endpoints
   - Webhook support for real-time processing
   - Integration with claims management systems

3. **Advanced Features**
   - OCR for scanned documents
   - Multi-language support
   - Duplicate claim detection
   - Automated document classification

4. **Monitoring & Analytics**
   - Processing metrics dashboard
   - Fraud detection accuracy tracking
   - SLA monitoring for routing queues

## 📄 License

This project is provided as a demonstration for the assessment.

## 👤 Author

Created as part of the Autonomous Insurance Claims Processing Agent assessment.

## 🙏 Acknowledgments

- ACORD form standards for insurance documentation
- Insurance industry best practices for claims processing
