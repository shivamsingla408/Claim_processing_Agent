# ⚡ Quick Start Guide

## Get Up and Running in 60 Seconds

### 1. Verify Files (5 seconds)
```bash
ls -la
# You should see:
# - claims_agent.py (main engine)
# - process_fnol.py (processing script)
# - 5 sample FNOL files
# - README.md
```

### 2. Install (10 seconds)
```bash
pip install PyPDF2
# That's it! Only one dependency for PDF support
```

### 3. Run (5 seconds)
```bash
python process_fnol.py
```

### 4. View Results (40 seconds)
```bash
# Check the outputs
cat outputs/sample_fnol_1_result.json

# View summary
cat outputs/processing_summary.json

# Open dashboard
open dashboard.html  # Mac
xdg-open dashboard.html  # Linux
start dashboard.html  # Windows
```

---

## What You'll See

### Console Output
```
Found 5 FNOL documents to process
================================================================================

Processing: sample_fnol_1.txt
--------------------------------------------------------------------------------
Policy Number: AUTO-2024-78945
Policyholder: Sarah Johnson
Estimated Damage: $2,850.00
Missing Fields: 0
Route: Fast-Track
Reasoning: Estimated damage $2,850.00 is below $25,000 threshold
Output saved to: outputs/sample_fnol_1_result.json
```

### JSON Output
```json
{
  "extractedFields": {
    "policy_number": "AUTO-2024-78945",
    "policyholder_name": "Sarah Johnson",
    "incident_date": "03/22/2024",
    "estimated_damage": 2850.0,
    ...
  },
  "missingFields": [],
  "recommendedRoute": "Fast-Track",
  "reasoning": "Estimated damage $2,850.00 is below $25,000 threshold"
}
```

---

## Common Commands

### Process Single File
```bash
python process_fnol.py path/to/your_fnol.txt
```

### Run Tests
```bash
python test_claims_agent.py
# Expected: 13/13 tests passing
```

### Interactive Demo
```bash
python demo.py
# Step-by-step walkthrough with visualizations
```

### Use as Library
```python
from claims_agent import ClaimsProcessingAgent

agent = ClaimsProcessingAgent()

# From file
result = agent.process_file("fnol.txt")

# From text
text = "Policy Number: ABC-123 ..."
result = agent.process_document(text)

print(result['recommendedRoute'])
print(result['reasoning'])
```

---

## File Structure

```
📦 Submission
├── 📄 claims_agent.py          ← Core processing engine
├── 📄 process_fnol.py          ← Batch processor
├── 📄 demo.py                  ← Interactive demo
├── 📄 test_claims_agent.py     ← Unit tests
│
├── 📄 sample_fnol_1.txt        ← Fast-track example
├── 📄 sample_fnol_2.txt        ← Missing fields example
├── 📄 sample_fnol_3.txt        ← Fraud detection example
├── 📄 sample_fnol_4.txt        ← Injury specialist example
├── 📄 sample_fnol_5.txt        ← Standard processing example
│
├── 📄 README.md                ← Full documentation
├── 📄 INTEGRATION_GUIDE.md     ← Production deployment
├── 📄 SUBMISSION_SUMMARY.md    ← Project overview
├── 📄 QUICK_START.md           ← This file
│
├── 📄 dashboard.html           ← Visual dashboard
├── 📄 system_architecture.svg  ← Architecture diagram
├── 📄 requirements.txt         ← Dependencies
│
└── 📁 outputs/                 ← Processing results
    ├── sample_fnol_1_result.json
    ├── sample_fnol_2_result.json
    ├── sample_fnol_3_result.json
    ├── sample_fnol_4_result.json
    ├── sample_fnol_5_result.json
    └── processing_summary.json
```

---

## Customization Examples

### Change Fast-Track Threshold
```python
# In claims_agent.py, line 17
FAST_TRACK_THRESHOLD = 30000  # Change from 25000 to 30000
```

### Add Fraud Keywords
```python
# In claims_agent.py, line 18-19
FRAUD_KEYWORDS = [
    'fraud', 'suspicious', 'staged',
    'your-custom-keyword'  # Add here
]
```

### Modify Mandatory Fields
```python
# In claims_agent.py, line 22-25
MANDATORY_FIELDS = [
    'policy_number',
    'policyholder_name',
    'your_new_field'  # Add here
]
```

---

## Troubleshooting

### Problem: "No module named 'PyPDF2'"
**Solution**: 
```bash
pip install PyPDF2
```

### Problem: "No FNOL documents found"
**Solution**: Make sure you're in the correct directory with sample files
```bash
ls sample_fnol*.txt
# Should show 5 files
```

### Problem: Permission denied
**Solution**: 
```bash
chmod +x process_fnol.py
# or run with python explicitly
python process_fnol.py
```

---

## Next Steps

1. ✅ Run the basic demo
2. 📖 Read the full README.md
3. 🧪 Run the test suite
4. 🎨 Open the dashboard
5. 🚀 Check INTEGRATION_GUIDE.md for production deployment

---

## Expected Results

| Metric | Value |
|--------|-------|
| Total Claims Processed | 5 |
| Fast-Track Claims | 1 (20%) |
| Manual Review Claims | 1 (20%) |
| Investigation Claims | 1 (20%) |
| Specialist Claims | 1 (20%) |
| Standard Claims | 1 (20%) |
| Total Damage | $142,800 |
| Average Damage | $28,560 |
| Processing Time | <1 second |
| Test Pass Rate | 100% (13/13) |

---

## Support

For detailed information:
- **Usage**: See README.md
- **Deployment**: See INTEGRATION_GUIDE.md
- **Overview**: See SUBMISSION_SUMMARY.md
- **Code**: Check inline comments in claims_agent.py

---

## Success Checklist

- [ ] Files extracted and verified
- [ ] Dependencies installed
- [ ] Sample processing completed
- [ ] All 5 routes demonstrated
- [ ] Tests passing (13/13)
- [ ] Dashboard viewed
- [ ] Ready to customize or integrate

**Time to complete**: ~1 minute  
**Complexity**: Beginner-friendly  
**Next**: Read the full documentation or start customizing!
