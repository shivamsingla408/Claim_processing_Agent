# API Integration Guide

## Production Deployment Guide for Claims Processing Agent

This guide explains how to integrate the Claims Processing Agent into a production insurance system.

## Architecture Overview

```
┌─────────────────┐
│  FNOL Document  │
│   (PDF/TXT)     │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│  Claims Processing API  │
│  - Field Extraction     │
│  - Validation           │
│  - Routing Logic        │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│   Routing Decisions     │
├─────────────────────────┤
│ • Fast-Track Queue      │
│ • Manual Review Queue   │
│ • Investigation Queue   │
│ • Specialist Queue      │
│ • Standard Queue        │
└─────────────────────────┘
```

## REST API Implementation

### 1. Flask API Example

```python
from flask import Flask, request, jsonify
from claims_agent import ClaimsProcessingAgent
import tempfile

app = Flask(__name__)
agent = ClaimsProcessingAgent()

@app.route('/api/v1/process-claim', methods=['POST'])
def process_claim():
    """
    Process a single FNOL document.
    
    Request:
        - multipart/form-data with 'file' field
        OR
        - application/json with 'text' field
    
    Response:
        {
            "success": true,
            "claim_id": "generated-uuid",
            "extractedFields": {...},
            "missingFields": [...],
            "recommendedRoute": "...",
            "reasoning": "..."
        }
    """
    try:
        # Handle file upload
        if 'file' in request.files:
            file = request.files['file']
            with tempfile.NamedTemporaryFile(delete=False, suffix='.txt') as tmp:
                file.save(tmp.name)
                result = agent.process_file(tmp.name)
        
        # Handle JSON text
        elif request.is_json:
            data = request.get_json()
            text = data.get('text', '')
            result = agent.process_document(text)
        
        else:
            return jsonify({
                'success': False,
                'error': 'No file or text provided'
            }), 400
        
        # Generate claim ID
        import uuid
        claim_id = str(uuid.uuid4())
        
        # Add metadata
        result['success'] = True
        result['claim_id'] = claim_id
        result['timestamp'] = datetime.now().isoformat()
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/v1/batch-process', methods=['POST'])
def batch_process():
    """
    Process multiple FNOL documents in batch.
    
    Request:
        - multipart/form-data with multiple 'files[]'
    
    Response:
        {
            "success": true,
            "processed": 5,
            "results": [...]
        }
    """
    files = request.files.getlist('files[]')
    results = []
    
    for file in files:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.txt') as tmp:
            file.save(tmp.name)
            result = agent.process_file(tmp.name)
            result['filename'] = file.filename
            results.append(result)
    
    return jsonify({
        'success': True,
        'processed': len(results),
        'results': results
    }), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

### 2. FastAPI Implementation

```python
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from claims_agent import ClaimsProcessingAgent

app = FastAPI(title="Claims Processing API")
agent = ClaimsProcessingAgent()

class ClaimText(BaseModel):
    text: str

class ProcessingResult(BaseModel):
    success: bool
    claim_id: str
    extractedFields: dict
    missingFields: List[str]
    recommendedRoute: str
    reasoning: str

@app.post("/api/v1/process-claim", response_model=ProcessingResult)
async def process_claim(file: UploadFile = File(...)):
    """Process uploaded FNOL document."""
    try:
        content = await file.read()
        text = content.decode('utf-8')
        result = agent.process_document(text)
        
        import uuid
        result['success'] = True
        result['claim_id'] = str(uuid.uuid4())
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/process-text")
async def process_text(claim: ClaimText):
    """Process FNOL text directly."""
    result = agent.process_document(claim.text)
    
    import uuid
    result['success'] = True
    result['claim_id'] = str(uuid.uuid4())
    
    return result
```

## Database Integration

### Schema for Processed Claims

```sql
CREATE TABLE processed_claims (
    claim_id VARCHAR(36) PRIMARY KEY,
    policy_number VARCHAR(50),
    policyholder_name VARCHAR(255),
    incident_date DATE,
    incident_location TEXT,
    estimated_damage DECIMAL(10, 2),
    claim_type VARCHAR(100),
    recommended_route VARCHAR(50),
    routing_reasoning TEXT,
    missing_fields_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending'
);

CREATE TABLE extracted_fields (
    id SERIAL PRIMARY KEY,
    claim_id VARCHAR(36) REFERENCES processed_claims(claim_id),
    field_name VARCHAR(100),
    field_value TEXT,
    confidence DECIMAL(3, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE missing_fields (
    id SERIAL PRIMARY KEY,
    claim_id VARCHAR(36) REFERENCES processed_claims(claim_id),
    field_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE routing_history (
    id SERIAL PRIMARY KEY,
    claim_id VARCHAR(36) REFERENCES processed_claims(claim_id),
    route VARCHAR(50),
    reasoning TEXT,
    routed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    routed_by VARCHAR(100)
);
```

### Python Database Integration Example

```python
import psycopg2
from datetime import datetime

class ClaimsDatabase:
    def __init__(self, connection_string):
        self.conn = psycopg2.connect(connection_string)
    
    def save_processed_claim(self, claim_id, result):
        """Save processed claim to database."""
        cursor = self.conn.cursor()
        
        # Insert main claim record
        cursor.execute("""
            INSERT INTO processed_claims (
                claim_id, policy_number, policyholder_name,
                incident_date, estimated_damage, claim_type,
                recommended_route, routing_reasoning,
                missing_fields_count, processed_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            claim_id,
            result['extractedFields'].get('policy_number'),
            result['extractedFields'].get('policyholder_name'),
            result['extractedFields'].get('incident_date'),
            result['extractedFields'].get('estimated_damage'),
            result['extractedFields'].get('claim_type'),
            result['recommendedRoute'],
            result['reasoning'],
            len(result['missingFields']),
            datetime.now()
        ))
        
        # Insert extracted fields
        for field_name, field_value in result['extractedFields'].items():
            cursor.execute("""
                INSERT INTO extracted_fields (claim_id, field_name, field_value)
                VALUES (%s, %s, %s)
            """, (claim_id, field_name, str(field_value)))
        
        # Insert missing fields
        for field_name in result['missingFields']:
            cursor.execute("""
                INSERT INTO missing_fields (claim_id, field_name)
                VALUES (%s, %s)
            """, (claim_id, field_name))
        
        self.conn.commit()
```

## Message Queue Integration (for async processing)

### RabbitMQ Example

```python
import pika
import json
from claims_agent import ClaimsProcessingAgent

class ClaimsWorker:
    def __init__(self, rabbitmq_host='localhost'):
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=rabbitmq_host)
        )
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue='fnol_processing')
        self.agent = ClaimsProcessingAgent()
    
    def callback(self, ch, method, properties, body):
        """Process message from queue."""
        try:
            data = json.loads(body)
            claim_text = data.get('text', '')
            
            # Process claim
            result = self.agent.process_document(claim_text)
            
            # Route to appropriate queue
            route = result['recommendedRoute'].lower().replace(' ', '_')
            routing_queue = f"claims_{route}"
            
            self.channel.queue_declare(queue=routing_queue)
            self.channel.basic_publish(
                exchange='',
                routing_key=routing_queue,
                body=json.dumps(result)
            )
            
            ch.basic_ack(delivery_tag=method.delivery_tag)
            
        except Exception as e:
            print(f"Error processing claim: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag)
    
    def start(self):
        """Start consuming messages."""
        self.channel.basic_consume(
            queue='fnol_processing',
            on_message_callback=self.callback
        )
        print('Claims worker started. Waiting for messages...')
        self.channel.start_consuming()
```

## Monitoring & Metrics

### Prometheus Metrics Example

```python
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Define metrics
claims_processed = Counter(
    'claims_processed_total',
    'Total number of claims processed',
    ['route']
)

processing_duration = Histogram(
    'claim_processing_duration_seconds',
    'Time spent processing claims'
)

missing_fields_gauge = Gauge(
    'claims_missing_fields',
    'Number of claims with missing fields'
)

fraud_indicators = Counter(
    'fraud_indicators_detected_total',
    'Number of fraud indicators detected'
)

# Instrument the agent
class InstrumentedClaimsAgent(ClaimsProcessingAgent):
    @processing_duration.time()
    def process_document(self, text):
        result = super().process_document(text)
        
        # Update metrics
        claims_processed.labels(route=result['recommendedRoute']).inc()
        
        if result['missingFields']:
            missing_fields_gauge.inc()
        
        if 'fraud' in result['reasoning'].lower():
            fraud_indicators.inc()
        
        return result

# Start metrics server
start_http_server(8000)
```

## Security Considerations

### 1. Input Validation

```python
def validate_fnol_input(text):
    """Validate FNOL input before processing."""
    # Check length
    if len(text) > 100000:  # 100KB limit
        raise ValueError("Input text too large")
    
    # Check for malicious content
    dangerous_patterns = ['<script', 'javascript:', 'eval(']
    for pattern in dangerous_patterns:
        if pattern in text.lower():
            raise ValueError("Potentially malicious content detected")
    
    return True
```

### 2. Rate Limiting

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

@app.route('/api/v1/process-claim', methods=['POST'])
@limiter.limit("10 per minute")
def process_claim():
    # ... processing logic
    pass
```

### 3. Authentication

```python
from functools import wraps
from flask import request, jsonify

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key or not validate_api_key(api_key):
            return jsonify({'error': 'Invalid API key'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/v1/process-claim', methods=['POST'])
@require_api_key
def process_claim():
    # ... processing logic
    pass
```

## Deployment Options

### 1. Docker Container

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY claims_agent.py .
COPY api_server.py .

EXPOSE 5000

CMD ["python", "api_server.py"]
```

### 2. Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: claims-processor
spec:
  replicas: 3
  selector:
    matchLabels:
      app: claims-processor
  template:
    metadata:
      labels:
        app: claims-processor
    spec:
      containers:
      - name: claims-processor
        image: claims-processor:latest
        ports:
        - containerPort: 5000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

## Performance Optimization

### 1. Caching

```python
from functools import lru_cache
import hashlib

class CachedClaimsAgent(ClaimsProcessingAgent):
    @lru_cache(maxsize=1000)
    def process_document_cached(self, text_hash):
        """Cache processing results based on text hash."""
        # This would need the actual text stored separately
        pass
    
    def process_document(self, text):
        # Create hash of input
        text_hash = hashlib.sha256(text.encode()).hexdigest()
        
        # Check cache
        # ... cache logic
        
        return super().process_document(text)
```

### 2. Async Processing

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

class AsyncClaimsAgent:
    def __init__(self):
        self.agent = ClaimsProcessingAgent()
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def process_multiple(self, texts):
        """Process multiple claims concurrently."""
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(
                self.executor,
                self.agent.process_document,
                text
            )
            for text in texts
        ]
        return await asyncio.gather(*tasks)
```

## Next Steps

1. **Testing**: Implement comprehensive integration tests
2. **Monitoring**: Set up logging and metrics collection
3. **Documentation**: Create API documentation (Swagger/OpenAPI)
4. **CI/CD**: Set up automated deployment pipeline
5. **Scalability**: Implement load balancing and auto-scaling
6. **ML Integration**: Add machine learning models for improved accuracy
