"""
Autonomous Insurance Claims Processing Agent
Extracts fields, validates data, and routes claims based on business rules.
"""

import re
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path


class ClaimsProcessingAgent:
    """Main agent for processing insurance FNOL documents."""
    
    # Routing thresholds and keywords
    FAST_TRACK_THRESHOLD = 25000
    FRAUD_KEYWORDS = ['fraud', 'fraudulent', 'inconsistent', 'staged', 'suspicious', 
                      'fabricated', 'false', 'questionable']
    
    # Mandatory fields for validation
    MANDATORY_FIELDS = [
        'policy_number', 'policyholder_name', 'incident_date', 
        'incident_location', 'incident_description', 'claimant_name',
        'claim_type', 'estimated_damage'
    ]
    
    def __init__(self):
        """Initialize the claims processing agent."""
        self.extracted_data = {}
        self.missing_fields = []
        self.routing_decision = ""
        self.reasoning = ""
    
    def extract_fields(self, text: str) -> Dict[str, Any]:
        """
        Extract key fields from FNOL document text.
        
        Args:
            text: Raw text from FNOL document
            
        Returns:
            Dictionary containing extracted fields
        """
        extracted = {}
        
        # Extract Policy Number (various formats)
        policy_match = re.search(r'Policy\s*(?:Number|#|No\.?)[:;\s]*([A-Z0-9\-]+)', text, re.IGNORECASE)
        if policy_match:
            extracted['policy_number'] = policy_match.group(1).strip()
        
        # Extract Policyholder Name
        policyholder_match = re.search(r'Policyholder\s*(?:Name)?[:;\s]*([A-Za-z\s\.]+?)(?:\n|Policy|Date|$)', text, re.IGNORECASE)
        if policyholder_match:
            extracted['policyholder_name'] = policyholder_match.group(1).strip()
        
        # Extract Effective Dates
        effective_date_match = re.search(r'Effective\s*Date[:;\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text, re.IGNORECASE)
        if effective_date_match:
            extracted['effective_date'] = effective_date_match.group(1).strip()
        
        expiry_date_match = re.search(r'Expiry\s*Date[:;\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text, re.IGNORECASE)
        if expiry_date_match:
            extracted['expiry_date'] = expiry_date_match.group(1).strip()
        
        # Extract Incident Date
        incident_date_match = re.search(r'(?:Incident|Loss)\s*Date[:;\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text, re.IGNORECASE)
        if incident_date_match:
            extracted['incident_date'] = incident_date_match.group(1).strip()
        
        # Extract Incident Time
        time_match = re.search(r'(?:Incident|Loss)\s*Time[:;\s]*(\d{1,2}:\d{2}\s*(?:AM|PM)?)', text, re.IGNORECASE)
        if time_match:
            extracted['incident_time'] = time_match.group(1).strip()
        
        # Extract Incident Location
        location_match = re.search(r'(?:Incident|Loss)\s*Location[:;\s]*([^\n]+)', text, re.IGNORECASE)
        if location_match:
            extracted['incident_location'] = location_match.group(1).strip()
        
        # Extract Incident Description
        desc_match = re.search(r'(?:Incident|Loss)\s*Description[:;\s]*([^\n]+(?:\n(?!\w+:)[^\n]+)*)', text, re.IGNORECASE)
        if desc_match:
            extracted['incident_description'] = desc_match.group(1).strip()
        
        # Extract Claimant Name
        claimant_match = re.search(r'Claimant\s*(?:Name)?[:;\s]*([A-Za-z\s\.]+?)(?:\n|Contact|Phone|Email|$)', text, re.IGNORECASE)
        if claimant_match:
            extracted['claimant_name'] = claimant_match.group(1).strip()
        
        # Extract Claimant Contact
        claimant_phone_match = re.search(r'Claimant.*?(?:Phone|Contact)[:;\s]*([0-9\-\(\)\s]+)', text, re.IGNORECASE)
        if claimant_phone_match:
            extracted['claimant_phone'] = claimant_phone_match.group(1).strip()
        
        claimant_email_match = re.search(r'Claimant.*?Email[:;\s]*([\w\.-]+@[\w\.-]+\.\w+)', text, re.IGNORECASE)
        if claimant_email_match:
            extracted['claimant_email'] = claimant_email_match.group(1).strip()
        
        # Extract Third Party Information
        third_party_match = re.search(r'Third\s*Party[:;\s]*([A-Za-z\s\.]+?)(?:\n|Contact|Phone|$)', text, re.IGNORECASE)
        if third_party_match:
            extracted['third_party_name'] = third_party_match.group(1).strip()
        
        third_party_contact_match = re.search(r'Third\s*Party.*?Contact[:;\s]*([0-9\-\(\)\s]+)', text, re.IGNORECASE)
        if third_party_contact_match:
            extracted['third_party_contact'] = third_party_contact_match.group(1).strip()
        
        # Extract Asset Type
        asset_type_match = re.search(r'Asset\s*Type[:;\s]*([^\n]+)', text, re.IGNORECASE)
        if asset_type_match:
            extracted['asset_type'] = asset_type_match.group(1).strip()
        
        # Extract Asset ID
        asset_id_match = re.search(r'Asset\s*(?:ID|Number)[:;\s]*([A-Z0-9\-]+)', text, re.IGNORECASE)
        if asset_id_match:
            extracted['asset_id'] = asset_id_match.group(1).strip()
        
        # Extract Estimated Damage (handle currency symbols)
        damage_match = re.search(r'Estimated\s*(?:Damage|Loss|Cost)[:;\s]*[\$£€]?\s*([0-9,]+(?:\.\d{2})?)', text, re.IGNORECASE)
        if damage_match:
            damage_str = damage_match.group(1).replace(',', '')
            extracted['estimated_damage'] = float(damage_str)
        
        # Extract Claim Type
        claim_type_match = re.search(r'Claim\s*Type[:;\s]*([^\n]+)', text, re.IGNORECASE)
        if claim_type_match:
            extracted['claim_type'] = claim_type_match.group(1).strip()
        
        # Extract Attachments
        attachments_match = re.search(r'Attachments?[:;\s]*([^\n]+)', text, re.IGNORECASE)
        if attachments_match:
            extracted['attachments'] = attachments_match.group(1).strip()
        
        # Extract Initial Estimate
        initial_estimate_match = re.search(r'Initial\s*Estimate[:;\s]*[\$£€]?\s*([0-9,]+(?:\.\d{2})?)', text, re.IGNORECASE)
        if initial_estimate_match:
            estimate_str = initial_estimate_match.group(1).replace(',', '')
            extracted['initial_estimate'] = float(estimate_str)
        
        self.extracted_data = extracted
        return extracted
    
    def identify_missing_fields(self) -> List[str]:
        """
        Identify missing mandatory fields.
        
        Returns:
            List of missing field names
        """
        missing = []
        for field in self.MANDATORY_FIELDS:
            if field not in self.extracted_data or not self.extracted_data[field]:
                # Convert snake_case to human-readable format
                readable_field = field.replace('_', ' ').title()
                missing.append(readable_field)
        
        self.missing_fields = missing
        return missing
    
    def classify_and_route(self) -> tuple[str, str]:
        """
        Classify claim and determine routing based on business rules.
        
        Returns:
            Tuple of (route, reasoning)
        """
        reasons = []
        route = "Standard Processing"
        
        # Check for missing mandatory fields (highest priority)
        if self.missing_fields:
            route = "Manual Review"
            reasons.append(f"Missing mandatory fields: {', '.join(self.missing_fields)}")
            self.routing_decision = route
            self.reasoning = "; ".join(reasons)
            return route, self.reasoning
        
        # Check for fraud indicators
        description = self.extracted_data.get('incident_description', '').lower()
        fraud_detected = any(keyword in description for keyword in self.FRAUD_KEYWORDS)
        
        if fraud_detected:
            route = "Investigation Queue"
            matched_keywords = [kw for kw in self.FRAUD_KEYWORDS if kw in description]
            reasons.append(f"Fraud indicators detected: {', '.join(matched_keywords)}")
            self.routing_decision = route
            self.reasoning = "; ".join(reasons)
            return route, self.reasoning
        
        # Check for injury claims
        claim_type = self.extracted_data.get('claim_type', '').lower()
        if 'injury' in claim_type or 'bodily' in claim_type or 'medical' in claim_type:
            route = "Specialist Queue"
            reasons.append("Claim involves bodily injury requiring specialist review")
            self.routing_decision = route
            self.reasoning = "; ".join(reasons)
            return route, self.reasoning
        
        # Check for fast-track eligibility
        estimated_damage = self.extracted_data.get('estimated_damage', 0)
        if estimated_damage < self.FAST_TRACK_THRESHOLD and estimated_damage > 0:
            route = "Fast-Track"
            reasons.append(f"Estimated damage ${estimated_damage:,.2f} is below ${self.FAST_TRACK_THRESHOLD:,} threshold")
            self.routing_decision = route
            self.reasoning = "; ".join(reasons)
            return route, self.reasoning
        
        # Default to standard processing
        if estimated_damage >= self.FAST_TRACK_THRESHOLD:
            reasons.append(f"Estimated damage ${estimated_damage:,.2f} requires standard processing")
        else:
            reasons.append("All validation checks passed, routed to standard queue")
        
        self.routing_decision = route
        self.reasoning = "; ".join(reasons)
        return route, self.reasoning
    
    def process_document(self, text: str) -> Dict[str, Any]:
        """
        Complete processing pipeline for a single FNOL document.
        
        Args:
            text: Raw text from FNOL document
            
        Returns:
            Dictionary with extraction results, missing fields, routing, and reasoning
        """
        # Extract fields
        extracted = self.extract_fields(text)
        
        # Identify missing fields
        missing = self.identify_missing_fields()
        
        # Classify and route
        route, reasoning = self.classify_and_route()
        
        # Build output
        output = {
            "extractedFields": extracted,
            "missingFields": missing,
            "recommendedRoute": route,
            "reasoning": reasoning
        }
        
        return output
    
    def process_file(self, filepath: str) -> Dict[str, Any]:
        """
        Process a FNOL document from file.
        
        Args:
            filepath: Path to the document file
            
        Returns:
            Processing results
        """
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        # Read file content
        if path.suffix.lower() == '.txt':
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
        elif path.suffix.lower() == '.pdf':
            # For PDF files, we'll need to extract text
            try:
                import PyPDF2
                with open(filepath, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text()
            except ImportError:
                raise ImportError("PyPDF2 is required for PDF processing. Install with: pip install PyPDF2")
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
        
        return self.process_document(text)
    
    def save_output(self, output: Dict[str, Any], output_path: str):
        """
        Save processing output to JSON file.
        
        Args:
            output: Processing results
            output_path: Path to save the output JSON
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    # Example usage
    agent = ClaimsProcessingAgent()
    
    # Process a sample document
    sample_text = """
    FIRST NOTICE OF LOSS
    
    Policy Number: AUTO-2024-78945
    Policyholder Name: John Smith
    Effective Date: 01/15/2024
    Expiry Date: 01/15/2025
    
    Incident Date: 03/22/2024
    Incident Time: 2:30 PM
    Incident Location: 123 Main Street, Springfield, IL 62701
    Incident Description: Rear-end collision at traffic light. Vehicle struck from behind while stopped.
    
    Claimant Name: John Smith
    Claimant Phone: (555) 123-4567
    Claimant Email: john.smith@email.com
    
    Asset Type: 2020 Honda Accord
    Asset ID: VIN-1HGCV1F30LA123456
    Estimated Damage: $8,500.00
    
    Claim Type: Property Damage
    Attachments: Photos, Police Report
    Initial Estimate: $8,500.00
    """
    
    result = agent.process_document(sample_text)
    print(json.dumps(result, indent=2))