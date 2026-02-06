"""
Main script to process multiple FNOL documents and generate reports.
"""

import json
import sys
from pathlib import Path
from claims_agent import ClaimsProcessingAgent


def process_all_documents(input_dir: str = ".", output_dir: str = "outputs"):
    """
    Process all FNOL documents in the input directory.
    
    Args:
        input_dir: Directory containing FNOL documents
        output_dir: Directory to save processing results
    """
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Initialize agent
    agent = ClaimsProcessingAgent()
    
    # Find all sample FNOL files
    input_path = Path(input_dir)
    fnol_files = sorted(input_path.glob("sample_fnol_*.txt"))
    
    if not fnol_files:
        print("No FNOL documents found. Looking for files matching 'sample_fnol_*.txt'")
        return
    
    print(f"Found {len(fnol_files)} FNOL documents to process\n")
    print("=" * 80)
    
    # Process each document
    results_summary = []
    
    for fnol_file in fnol_files:
        print(f"\nProcessing: {fnol_file.name}")
        print("-" * 80)
        
        try:
            # Process the document
            result = agent.process_file(str(fnol_file))
            
            # Save individual result
            output_file = output_path / f"{fnol_file.stem}_result.json"
            agent.save_output(result, str(output_file))
            
            # Display summary
            print(f"Policy Number: {result['extractedFields'].get('policy_number', 'N/A')}")
            print(f"Policyholder: {result['extractedFields'].get('policyholder_name', 'N/A')}")
            print(f"Estimated Damage: ${result['extractedFields'].get('estimated_damage', 0):,.2f}")
            print(f"Missing Fields: {len(result['missingFields'])}")
            if result['missingFields']:
                print(f"  - {', '.join(result['missingFields'])}")
            print(f"Route: {result['recommendedRoute']}")
            print(f"Reasoning: {result['reasoning']}")
            print(f"Output saved to: {output_file}")
            
            # Add to summary
            results_summary.append({
                "filename": fnol_file.name,
                "policy_number": result['extractedFields'].get('policy_number', 'N/A'),
                "route": result['recommendedRoute'],
                "estimated_damage": result['extractedFields'].get('estimated_damage', 0),
                "missing_fields_count": len(result['missingFields'])
            })
            
        except Exception as e:
            print(f"Error processing {fnol_file.name}: {str(e)}")
            import traceback
            traceback.print_exc()
    
    # Save summary report
    summary_file = output_path / "processing_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(results_summary, f, indent=2)
    
    print("\n" + "=" * 80)
    print("\nProcessing Summary:")
    print(f"Total documents processed: {len(results_summary)}")
    print(f"Summary saved to: {summary_file}")
    
    # Display routing distribution
    routes = {}
    for item in results_summary:
        route = item['route']
        routes[route] = routes.get(route, 0) + 1
    
    print("\nRouting Distribution:")
    for route, count in sorted(routes.items()):
        print(f"  - {route}: {count}")
    
    print("\n" + "=" * 80)


def process_single_document(filepath: str, output_dir: str = "outputs"):
    """
    Process a single FNOL document.
    
    Args:
        filepath: Path to the FNOL document
        output_dir: Directory to save processing results
    """
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Initialize agent
    agent = ClaimsProcessingAgent()
    
    # Process the document
    print(f"Processing: {filepath}")
    print("=" * 80)
    
    result = agent.process_file(filepath)
    
    # Save result
    file_path = Path(filepath)
    output_file = output_path / f"{file_path.stem}_result.json"
    agent.save_output(result, str(output_file))
    
    # Display result
    print(json.dumps(result, indent=2))
    print(f"\nOutput saved to: {output_file}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Process specific file
        process_single_document(sys.argv[1])
    else:
        # Process all sample documents
        process_all_documents()
