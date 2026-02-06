"""
Unit tests for the Claims Processing Agent
"""

import unittest
import json
from claims_agent import ClaimsProcessingAgent


class TestClaimsProcessingAgent(unittest.TestCase):
    """Test cases for ClaimsProcessingAgent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.agent = ClaimsProcessingAgent()
    
    def test_extract_policy_number(self):
        """Test policy number extraction."""
        text = "Policy Number: AUTO-2024-12345"
        result = self.agent.extract_fields(text)
        self.assertEqual(result.get('policy_number'), 'AUTO-2024-12345')
    
    def test_extract_estimated_damage(self):
        """Test damage amount extraction with currency symbols."""
        test_cases = [
            ("Estimated Damage: $15,000.00", 15000.0),
            ("Estimated Damage: 25000", 25000.0),
            ("Estimated Loss: $1,234.56", 1234.56),
        ]
        
        for text, expected in test_cases:
            result = self.agent.extract_fields(text)
            self.assertEqual(result.get('estimated_damage'), expected)
    
    def test_fast_track_routing(self):
        """Test fast-track routing for low-value claims."""
        text = """
        Policy Number: TEST-001
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: Minor damage
        Claimant Name: Test User
        Claim Type: Property Damage
        Estimated Damage: $5,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Fast-Track')
        self.assertEqual(len(result['missingFields']), 0)
    
    def test_manual_review_routing(self):
        """Test manual review routing for missing fields."""
        text = """
        Policy Number: TEST-002
        Policyholder Name: Test User
        Estimated Damage: $10,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Manual Review')
        self.assertGreater(len(result['missingFields']), 0)
    
    def test_fraud_detection(self):
        """Test fraud indicator detection."""
        text = """
        Policy Number: TEST-003
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: The circumstances appear fraudulent and staged
        Claimant Name: Test User
        Claim Type: Theft
        Estimated Damage: $30,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Investigation Queue')
        self.assertIn('fraud', result['reasoning'].lower())
    
    def test_injury_claim_routing(self):
        """Test specialist routing for bodily injury claims."""
        text = """
        Policy Number: TEST-004
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: Accident with injuries
        Claimant Name: Test User
        Claim Type: Bodily Injury
        Estimated Damage: $15,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Specialist Queue')
    
    def test_standard_processing_routing(self):
        """Test standard processing for high-value claims."""
        text = """
        Policy Number: TEST-005
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: Major collision damage
        Claimant Name: Test User
        Claim Type: Collision
        Estimated Damage: $50,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Standard Processing')
    
    def test_multiple_fraud_keywords(self):
        """Test detection of multiple fraud indicators."""
        text = """
        Policy Number: TEST-006
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: Story is inconsistent and suspicious
        Claimant Name: Test User
        Claim Type: Theft
        Estimated Damage: $20,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Investigation Queue')
        self.assertIn('inconsistent', result['reasoning'].lower())
        self.assertIn('suspicious', result['reasoning'].lower())
    
    def test_missing_mandatory_fields(self):
        """Test identification of all missing mandatory fields."""
        text = "Policy Number: TEST-007"
        
        result = self.agent.process_document(text)
        self.assertGreater(len(result['missingFields']), 5)
        self.assertEqual(result['recommendedRoute'], 'Manual Review')
    
    def test_output_format(self):
        """Test that output matches expected JSON format."""
        text = """
        Policy Number: TEST-008
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: Test description
        Claimant Name: Test User
        Claim Type: Property Damage
        Estimated Damage: $1,000
        """
        
        result = self.agent.process_document(text)
        
        # Check required keys
        self.assertIn('extractedFields', result)
        self.assertIn('missingFields', result)
        self.assertIn('recommendedRoute', result)
        self.assertIn('reasoning', result)
        
        # Check types
        self.assertIsInstance(result['extractedFields'], dict)
        self.assertIsInstance(result['missingFields'], list)
        self.assertIsInstance(result['recommendedRoute'], str)
        self.assertIsInstance(result['reasoning'], str)


class TestRoutingPriority(unittest.TestCase):
    """Test routing rule priority."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.agent = ClaimsProcessingAgent()
    
    def test_missing_fields_takes_priority_over_fraud(self):
        """Test that missing fields route to manual review even with fraud indicators."""
        text = """
        Policy Number: TEST-009
        Incident Description: This is clearly fraudulent and staged
        Estimated Damage: $10,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Manual Review')
    
    def test_fraud_takes_priority_over_injury(self):
        """Test that fraud detection takes priority over injury routing."""
        text = """
        Policy Number: TEST-010
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: Suspicious staged accident with injuries
        Claimant Name: Test User
        Claim Type: Bodily Injury
        Estimated Damage: $15,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Investigation Queue')
    
    def test_injury_takes_priority_over_fast_track(self):
        """Test that injury claims go to specialist even if low value."""
        text = """
        Policy Number: TEST-011
        Policyholder Name: Test User
        Incident Date: 01/01/2024
        Incident Location: Test Location
        Incident Description: Minor accident with whiplash
        Claimant Name: Test User
        Claim Type: Bodily Injury
        Estimated Damage: $5,000
        """
        
        result = self.agent.process_document(text)
        self.assertEqual(result['recommendedRoute'], 'Specialist Queue')


def run_tests():
    """Run all tests with detailed output."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestClaimsProcessingAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestRoutingPriority))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 80)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
