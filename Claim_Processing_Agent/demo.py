"""
Interactive demo script for the Claims Processing Agent
Provides enhanced visualization and step-by-step demonstration
"""

import json
from pathlib import Path
from claims_agent import ClaimsProcessingAgent


def print_header(text, char="="):
    """Print formatted header."""
    print(f"\n{char * 80}")
    print(f"  {text}")
    print(f"{char * 80}\n")


def print_section(text):
    """Print formatted section."""
    print(f"\n{'─' * 80}")
    print(f"  {text}")
    print(f"{'─' * 80}")


def display_extracted_fields(fields):
    """Display extracted fields in a formatted table."""
    print("\n📋 EXTRACTED FIELDS:")
    print("─" * 80)
    
    field_groups = {
        "Policy Information": ["policy_number", "policyholder_name", "effective_date", "expiry_date"],
        "Incident Details": ["incident_date", "incident_time", "incident_location", "incident_description"],
        "Claimant Information": ["claimant_name", "claimant_phone", "claimant_email"],
        "Asset Information": ["asset_type", "asset_id", "estimated_damage"],
        "Claim Details": ["claim_type", "attachments", "initial_estimate"]
    }
    
    for group_name, field_list in field_groups.items():
        print(f"\n  {group_name}:")
        for field in field_list:
            if field in fields:
                value = fields[field]
                # Format currency
                if isinstance(value, (int, float)) and 'damage' in field or 'estimate' in field:
                    value = f"${value:,.2f}"
                # Truncate long descriptions
                if isinstance(value, str) and len(value) > 70:
                    value = value[:67] + "..."
                field_display = field.replace('_', ' ').title()
                print(f"    • {field_display:.<30} {value}")


def display_routing_decision(route, reasoning, missing_fields):
    """Display routing decision with visual indicators."""
    print("\n🎯 ROUTING DECISION:")
    print("─" * 80)
    
    # Route emoji indicators
    route_emoji = {
        "Fast-Track": "⚡",
        "Manual Review": "👤",
        "Investigation Queue": "🔍",
        "Specialist Queue": "🏥",
        "Standard Processing": "📊"
    }
    
    emoji = route_emoji.get(route, "📋")
    print(f"\n  Route: {emoji} {route}")
    print(f"  Reasoning: {reasoning}")
    
    if missing_fields:
        print(f"\n  ⚠️  Missing Fields ({len(missing_fields)}):")
        for field in missing_fields:
            print(f"    • {field}")


def run_demo():
    """Run interactive demonstration."""
    print_header("🤖 AUTONOMOUS INSURANCE CLAIMS PROCESSING AGENT", "=")
    print("  Intelligent FNOL Processing with Automated Routing")
    
    agent = ClaimsProcessingAgent()
    
    # Get sample files
    sample_files = sorted(Path(".").glob("sample_fnol_*.txt"))
    
    if not sample_files:
        print("❌ No sample FNOL files found!")
        return
    
    print(f"\n📁 Found {len(sample_files)} sample FNOL documents\n")
    
    # Process each file with detailed output
    for idx, fnol_file in enumerate(sample_files, 1):
        print_header(f"DOCUMENT {idx}/{len(sample_files)}: {fnol_file.name}", "=")
        
        # Read and display original content (first few lines)
        print_section("Original Document (Preview)")
        with open(fnol_file, 'r') as f:
            lines = f.readlines()[:10]
            for line in lines:
                print(f"  {line.rstrip()}")
            if len(lines) > 10:
                print("  ...")
        
        # Process document
        print_section("Processing...")
        result = agent.process_file(str(fnol_file))
        
        # Display results
        display_extracted_fields(result['extractedFields'])
        display_routing_decision(
            result['recommendedRoute'],
            result['reasoning'],
            result['missingFields']
        )
        
        print("\n" + "─" * 80)
        input("\n  Press Enter to continue to next document...")
    
    # Final summary
    print_header("📊 PROCESSING SUMMARY", "=")
    
    summary_file = Path("outputs/processing_summary.json")
    if summary_file.exists():
        with open(summary_file) as f:
            summary = json.load(f)
        
        # Route distribution
        routes = {}
        total_damage = 0
        
        for item in summary:
            route = item['route']
            routes[route] = routes.get(route, 0) + 1
            total_damage += item.get('estimated_damage', 0)
        
        print("\n  Route Distribution:")
        for route, count in sorted(routes.items()):
            percentage = (count / len(summary)) * 100
            bar = "█" * int(percentage / 5)
            print(f"    {route:.<30} {count} ({percentage:.0f}%) {bar}")
        
        print(f"\n  Total Claims Processed: {len(summary)}")
        print(f"  Total Estimated Damage: ${total_damage:,.2f}")
        print(f"  Average Damage per Claim: ${total_damage / len(summary):,.2f}")
    
    print_header("✅ DEMO COMPLETE", "=")
    print("  All results saved to ./outputs/ directory")
    print("  Review individual JSON files for detailed extraction data\n")


if __name__ == "__main__":
    run_demo()
