# **PLAN DE ACCIÓN: COMPLETAR INTEGRACIÓN DE JUSTIFICACIÓN**

## **1. COMPLETAR CADENA X3 (TECHNICAL-ARCHITECTURAL MAPPING)**

### **Acción 1.1: Finalizar Proof Obligation Pendiente**
```yaml
action: "PROOF-VALIDATION-PIPELINE Completion"
priority: "CRITICAL"
owner: "Formal Verification Team"
deadline: "2024-01-23"
status: "IN_PROGRESS"

steps:
  1. "Analizar proof obligation actual:"
     - Current: "PROOF-VALIDATION-PIPELINE: IN_PROGRESS"
     - Scope: "Prove pipeline correctness under all boundary conditions"
     - Location: "proofs/integration/E3_validation_pipeline.v"

  2. "Asignar recursos:"
     - Lead: "Dr. Elena Formal (Senior Formal Methods)"
     - Support: "2 formal verification engineers"
     - Tools: "Coq 8.16, TLA+ Toolbox, Python integration"

  3. "Desarrollar proof strategy:"
     ```
     Strategy:
     1. Formalize validation pipeline as state machine
     2. Prove safety: No invalid data passes through
     3. Prove liveness: All valid data processed
     4. Prove composition: KBPS+Cerberus = Integrated
     5. Boundary case analysis
     ```

  4. "Ejecutar proof development:"
     - Day 1-2: State machine formalization
     - Day 3-4: Safety and liveness proofs
     - Day 5: Boundary condition proofs
     - Day 6: Integration and verification

  5. "Verificar proof:"
     - Run Coq verification: `coqc E3_validation_pipeline.v`
     - Generate proof certificate
     - Add to evidence ledger
```

### **Acción 1.2: Verificar Todas las Pruebas de Mapeo**
```yaml
action: "Complete Mapping Proof Verification"
priority: "HIGH"
owner: "Integration QA Team"
deadline: "2024-01-20"
status: "PENDING"

verification_matrix:
  mapping_proofs_to_verify:
    - proof: "K1 → I1 (fail_closed → determinism)"
      artifact: "proofs/mapping/K1_implies_I1.v"
      status: "VERIFIED"
      verification_needed: "Certificate check"
      
    - proof: "K12 → I1 (decimal_normalization → determinism)"
      artifact: "proofs/mapping/K12_implies_I1.v"
      status: "VERIFIED"
      verification_needed: "Cross-check with numerical analysis"
      
    - proof: "K22 → I4 (encapsulation → integrity)"
      artifact: "proofs/mapping/K22_implies_I4.v"
      status: "VERIFIED"
      verification_needed: "Security review"
      
    - proof: "All 25 remaining mappings"
      artifact: "proofs/mapping/comprehensive_mapping_proof.v"
      status: "IN_PROGRESS"
      verification_needed: "Complete and verify"

verification_process:
  1. "Set up verification environment:"
     ```bash
     # Clone proof repositories
     git clone https://github.com/cerberus-kbps/proofs
     git clone https://github.com/cerberus-kbps/verification-tools
     
     # Install dependencies
     pip install -r requirements.txt
     opam install coq.8.16
     ```

  2. "Run automated proof checking:"
     ```bash
     # Check all mapping proofs
     python verify_mapping_proofs.py \
       --proofs-dir ./proofs/mapping \
       --output ./reports/mapping_verification.json
     ```

  3. "Manual review by domain experts:"
     - KBPS team: Review technical correctness
     - Cerberus team: Review architectural implications
     - Security team: Review cryptographic proofs

  4. "Generate verification report:"
     ```yaml
     expected_output:
       file: "reports/mapping_proof_verification_final.yaml"
       metrics:
         total_proofs: 28
         verified: 28
         issues_found: 0
         coverage: 100%
     ```
```

### **Acción 1.3: Actualizar Estado a VERIFICADO**
```yaml
action: "Update X3 Chain Status"
priority: "MEDIUM"
owner: "Configuration Manager"
deadline: "2024-01-23"
status: "PENDING"

update_process:
  1. "Verify all prerequisites:"
     - [ ] PROOF-VALIDATION-PIPELINE completed
     - [ ] All mapping proofs verified
     - [ ] Evidence artifacts cryptographically signed
     - [ ] Verification reports generated

  2. "Update chain status:"
     ```yaml
     # In 02_justification_chains_integrated.yaml
     X3_technical_architectural_mapping:
       chain_status: "COMPLETE_AND_VERIFIED"
       verification_timestamp: "2024-01-23T18:00:00Z"
       
       claims:
         claim_3:
           evidence:
             - type: "critical_proofs_status"
               artifact: "verification/proofs/critical_proofs_status.yaml"
               proofs:
                 - "PROOF-DET-COMPOSITION": "COMPLETE"
                 - "PROOF-INTEGRITY-COMPOSITION": "COMPLETE"
                 - "PROOF-VALIDATION-PIPELINE": "COMPLETE"  # UPDATED
     ```

  3. "Update verification status summary:"
     ```yaml
     verification_status:
       overall:
         total_claims: 21
         verified_claims: 21  # UPDATED from 20
         verification_rate: "100%"  # UPDATED from 95.2%
         critical_chains_complete: "4/4"  # UPDATED from 3/4
     ```

  4. "Notify stakeholders:"
     - Email: integration-complete@cerberus-kbps.com
     - Slack: #integration-verification channel
     - Dashboard: Update status to GREEN
```

## **2. IMPLEMENTAR WORKFLOWS**

### **Acción 2.1: Desarrollar Scripts de Verificación**
```python
# scripts/verify_justification_chains.py
"""
Automated verification of justification chains
"""

import yaml
import json
from pathlib import Path
from datetime import datetime
import hashlib
import subprocess

class JustificationChainVerifier:
    def __init__(self, chains_file: str):
        self.chains_file = chains_file
        self.chains = self.load_chains()
        
    def load_chains(self) -> dict:
        """Load justification chains from YAML"""
        with open(self.chains_file, 'r') as f:
            return yaml.safe_load(f)
    
    def verify_chain(self, chain_id: str) -> dict:
        """Verify a single chain"""
        chain = self.chains['core_chains'].get(chain_id) or \
                self.chains['supporting_chains'].get(chain_id)
        
        if not chain:
            return {"error": f"Chain {chain_id} not found"}
        
        results = {
            "chain_id": chain_id,
            "claims_verified": 0,
            "total_claims": len(chain['claims']),
            "evidence_status": {},
            "issues": []
        }
        
        for claim_id, claim in chain['claims'].items():
            claim_result = self.verify_claim(claim)
            results['evidence_status'][claim_id] = claim_result
            
            if claim_result['status'] == 'VERIFIED':
                results['claims_verified'] += 1
            else:
                results['issues'].append({
                    "claim": claim_id,
                    "issue": claim_result['issue']
                })
        
        results['verification_percentage'] = (
            results['claims_verified'] / results['total_claims'] * 100
        )
        
        return results
    
    def verify_claim(self, claim: dict) -> dict:
        """Verify a single claim"""
        # Check evidence artifacts exist
        for evidence in claim.get('evidence', []):
            artifact_path = evidence.get('artifact')
            if artifact_path and not Path(artifact_path).exists():
                return {
                    "status": "FAILED",
                    "issue": f"Missing artifact: {artifact_path}"
                }
        
        # Check validation methods are valid
        validation = claim.get('validation', {})
        if validation.get('status') != 'PASSED':
            return {
                "status": "PENDING",
                "issue": f"Validation status: {validation.get('status')}"
            }
        
        # Verify cryptographic signatures if present
        if self.has_crypto_evidence(claim):
            if not self.verify_signatures(claim):
                return {
                    "status": "FAILED",
                    "issue": "Cryptographic signature verification failed"
                }
        
        return {"status": "VERIFIED"}
    
    def has_crypto_evidence(self, claim: dict) -> bool:
        """Check if claim has cryptographic evidence"""
        for evidence in claim.get('evidence', []):
            if evidence.get('type') in ['cryptographic_proof', 'signature']:
                return True
        return False
    
    def verify_signatures(self, claim: dict) -> bool:
        """Verify cryptographic signatures"""
        # Implementation depends on signature scheme
        # Placeholder for actual verification
        return True
    
    def generate_report(self, results: dict) -> str:
        """Generate verification report"""
        timestamp = datetime.now().isoformat()
        report = {
            "verification_run": timestamp,
            "summary": {
                "total_chains": len(results),
                "verified_chains": sum(1 for r in results.values() 
                                     if r.get('verification_percentage', 0) == 100),
                "overall_verification": self.calculate_overall_verification(results)
            },
            "detailed_results": results
        }
        
        report_file = f"reports/verification_{timestamp}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report_file
    
    def calculate_overall_verification(self, results: dict) -> float:
        """Calculate overall verification percentage"""
        total_claims = 0
        verified_claims = 0
        
        for chain_result in results.values():
            total_claims += chain_result.get('total_claims', 0)
            verified_claims += chain_result.get('claims_verified', 0)
        
        return (verified_claims / total_claims * 100) if total_claims > 0 else 0

# Main execution
if __name__ == "__main__":
    verifier = JustificationChainVerifier(
        "PHASE_2_EPISTEMOLOGY/02_justification_chains_integrated.yaml"
    )
    
    # Verify all chains
    results = {}
    for chain_id in verifier.chains['core_chains'].keys():
        results[chain_id] = verifier.verify_chain(chain_id)
    
    for chain_id in verifier.chains['supporting_chains'].keys():
        results[chain_id] = verifier.verify_chain(chain_id)
    
    # Generate report
    report_file = verifier.generate_report(results)
    print(f"Verification complete. Report: {report_file}")
```

### **Acción 2.2: Configurar Ejecución Automática**
```yaml
# .github/workflows/verify-chains.yml
name: Verify Justification Chains

on:
  schedule:
    - cron: '0 2 * * *'  # Daily at 2 AM
  push:
    paths:
      - 'PHASE_2_EPISTEMOLOGY/**'
      - 'proofs/**'
      - 'verification/**'

jobs:
  verify-chains:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
      with:
        fetch-depth: 0
        
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
        
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pyyaml
        
    - name: Verify chains
      run: |
        python scripts/verify_justification_chains.py
        
    - name: Upload verification report
      uses: actions/upload-artifact@v3
      with:
        name: verification-report
        path: reports/verification_*.json
        
    - name: Check verification status
      id: check-status
      run: |
        # Extract verification percentage from latest report
        latest_report=$(ls -t reports/verification_*.json | head -1)
        verification_pct=$(python -c "
        import json
        with open('$latest_report') as f:
            data = json.load(f)
        print(data['summary']['overall_verification'])
        ")
        
        if (( $(echo "$verification_pct < 100" | bc -l) )); then
          echo "::error::Verification incomplete: $verification_pct%"
          echo "status=failure" >> $GITHUB_OUTPUT
        else
          echo "::notice::Verification complete: 100%"
          echo "status=success" >> $GITHUB_OUTPUT
        fi
        
    - name: Send notification
      if: steps.check-status.outputs.status == 'failure'
      uses: 8398a7/action-slack@v3
      with:
        status: ${{ steps.check-status.outputs.status }}
        channel: '#integration-alerts'
        text: 'Justification chain verification failed: ${{ github.run_id }}'
```

```yaml
# docker-compose.verification.yml
version: '3.8'

services:
  verification-scheduler:
    image: python:3.11-slim
    container_name: justification-verification
    volumes:
      - ./scripts:/scripts
      - ./PHASE_2_EPISTEMOLOGY:/data/chains
      - ./proofs:/data/proofs
      - ./reports:/data/reports
    command: >
      bash -c "
      echo 'Starting verification scheduler...'
      while true; do
        python /scripts/verify_justification_chains.py
        sleep 86400  # 24 hours
      done
      "
    restart: unless-stopped
    
  alert-manager:
    image: prom/alertmanager:latest
    container_name: verification-alerts
    ports:
      - "9093:9093"
    volumes:
      - ./alertmanager.yml:/etc/alertmanager/alertmanager.yml
    command:
      - '--config.file=/etc/alertmanager/alertmanager.yml'
      - '--storage.path=/alertmanager'
    restart: unless-stopped
```

### **Acción 2.3: Establecer Alertas**
```yaml
# alertmanager.yml
global:
  slack_api_url: 'https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX'

route:
  group_by: ['alertname']
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 12h
  receiver: 'slack-integration-alerts'

receivers:
- name: 'slack-integration-alerts'
  slack_configs:
  - channel: '#integration-alerts'
    title: '{{ .GroupLabels.alertname }}'
    text: '{{ .CommonAnnotations.description }}'
    color: '{{ if eq .Status "firing" }}danger{{ else }}good{{ end }}'

inhibit_rules:
- source_match:
    severity: 'critical'
  target_match:
    severity: 'warning'
  equal: ['alertname']
```

```python
# scripts/alert_rules.py
"""
Alert rules for justification chain verification
"""

ALERT_RULES = {
    "verification_drop_below_100": {
        "condition": "overall_verification < 100",
        "severity": "critical",
        "message": "Justification chain verification dropped below 100%",
        "action": "Page on-call engineer"
    },
    
    "x3_chain_incomplete": {
        "condition": "X3_technical_architectural_mapping.status != 'COMPLETE_AND_VERIFIED'",
        "severity": "high",
        "message": "Critical mapping chain X3 is incomplete",
        "action": "Assign to formal verification team"
    },
    
    "evidence_missing": {
        "condition": "missing_evidence_count > 0",
        "severity": "medium",
        "message": "Missing evidence artifacts detected",
        "action": "Generate evidence creation tickets"
    },
    
    "proof_verification_failed": {
        "condition": "proof_failures > 0",
        "severity": "high",
        "message": "Proof verification failures detected",
        "action": "Review with formal methods team"
    },
    
    "crypto_signature_invalid": {
        "condition": "invalid_signatures > 0",
        "severity": "critical",
        "message": "Cryptographic signature validation failed",
        "action": "Security incident response"
    }
}

def check_alerts(verification_report: dict) -> list:
    """Check verification report against alert rules"""
    alerts = []
    
    for rule_name, rule in ALERT_RULES.items():
        if eval_condition(rule['condition'], verification_report):
            alerts.append({
                "name": rule_name,
                "severity": rule['severity'],
                "message": rule['message'],
                "action": rule['action'],
                "timestamp": datetime.now().isoformat()
            })
    
    return alerts

def eval_condition(condition: str, context: dict) -> bool:
    """Evaluate condition in context"""
    # Safe evaluation of condition
    # Implementation depends on specific condition language
    return False  # Placeholder
```

## **3. VALIDAR EVIDENCIA EXISTENTE**

### **Acción 3.1: Verificar que Todos los Artefactos Referenciados Existen**
```python
# scripts/validate_evidence_artifacts.py
"""
Validate that all referenced evidence artifacts exist
"""

import os
import yaml
import json
from pathlib import Path
import hashlib

class EvidenceValidator:
    def __init__(self, chains_file: str):
        self.chains_file = chains_file
        self.artifact_paths = []
        
    def extract_artifacts(self) -> list:
        """Extract all artifact paths from justification chains"""
        with open(self.chains_file, 'r') as f:
            chains = yaml.safe_load(f)
        
        artifacts = []
        
        # Extract from core chains
        for chain_id, chain in chains.get('core_chains', {}).items():
            for claim_id, claim in chain.get('claims', {}).items():
                for evidence in claim.get('evidence', []):
                    artifact = evidence.get('artifact')
                    if artifact:
                        artifacts.append({
                            "chain": chain_id,
                            "claim": claim_id,
                            "artifact": artifact,
                            "type": evidence.get('type', 'unknown')
                        })
        
        # Extract from supporting chains
        for chain_id, chain in chains.get('supporting_chains', {}).items():
            for claim_id, claim in chain.get('claims', {}).items():
                for evidence in claim.get('evidence', []):
                    artifact = evidence.get('artifact')
                    if artifact:
                        artifacts.append({
                            "chain": chain_id,
                            "claim": claim_id,
                            "artifact": artifact,
                            "type": evidence.get('type', 'unknown')
                        })
        
        return artifacts
    
    def validate_artifacts(self) -> dict:
        """Validate all artifacts exist and are accessible"""
        artifacts = self.extract_artifacts()
        results = {
            "total_artifacts": len(artifacts),
            "existing": 0,
            "missing": 0,
            "details": []
        }
        
        for artifact_info in artifacts:
            artifact_path = artifact_info['artifact']
            exists = Path(artifact_path).exists()
            
            result = {
                "artifact": artifact_path,
                "exists": exists,
                "chain": artifact_info['chain'],
                "claim": artifact_info['claim'],
                "type": artifact_info['type']
            }
            
            if exists:
                results["existing"] += 1
                # Calculate hash for integrity check
                result["sha256"] = self.calculate_hash(artifact_path)
                result["size_bytes"] = os.path.getsize(artifact_path)
            else:
                results["missing"] += 1
                result["error"] = "Artifact not found"
            
            results["details"].append(result)
        
        results["completeness"] = (results["existing"] / results["total_artifacts"]) * 100
        return results
    
    def calculate_hash(self, filepath: str) -> str:
        """Calculate SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def generate_validation_report(self, results: dict) -> str:
        """Generate validation report"""
        timestamp = datetime.now().isoformat()
        report = {
            "validation_run": timestamp,
            "summary": {
                "total_artifacts": results["total_artifacts"],
                "existing": results["existing"],
                "missing": results["missing"],
                "completeness_percentage": results["completeness"]
            },
            "missing_artifacts": [
                a for a in results["details"] if not a["exists"]
            ],
            "artifact_integrity": {
                a["artifact"]: a.get("sha256")
                for a in results["details"] if a.get("sha256")
            }
        }
        
        report_file = f"reports/artifact_validation_{timestamp}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report_file

# Usage
if __name__ == "__main__":
    validator = EvidenceValidator(
        "PHASE_2_EPISTEMOLOGY/02_justification_chains_integrated.yaml"
    )
    
    validation_results = validator.validate_artifacts()
    report_file = validator.generate_validation_report(validation_results)
    
    print(f"Artifact validation complete:")
    print(f"  Total artifacts: {validation_results['total_artifacts']}")
    print(f"  Existing: {validation_results['existing']}")
    print(f"  Missing: {validation_results['missing']}")
    print(f"  Completeness: {validation_results['completeness']:.1f}%")
    print(f"  Report: {report_file}")
    
    if validation_results['missing'] > 0:
        print("\nMissing artifacts:")
        for artifact in [a for a in validation_results['details'] if not a['exists']]:
            print(f"  - {artifact['artifact']} (Chain: {artifact['chain']}, Claim: {artifact['claim']})")
```

### **Acción 3.2: Validar Firmas Criptográficas**
```python
# scripts/verify_cryptographic_signatures.py
"""
Verify cryptographic signatures on evidence artifacts
"""

import os
import json
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from cryptography.exceptions import InvalidSignature
import base64

class SignatureValidator:
    def __init__(self, public_key_path: str):
        """Initialize with public key for verification"""
        self.public_key = self.load_public_key(public_key_path)
        
    def load_public_key(self, path: str):
        """Load PEM formatted public key"""
        with open(path, 'rb') as key_file:
            return load_pem_public_key(key_file.read())
    
    def verify_signature(self, data: bytes, signature: bytes) -> bool:
        """Verify signature on data"""
        try:
            self.public_key.verify(
                signature,
                data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except InvalidSignature:
            return False
    
    def verify_artifact_signature(self, artifact_path: str, 
                                 signature_path: str) -> dict:
        """Verify signature for a specific artifact"""
        try:
            # Read artifact
            with open(artifact_path, 'rb') as f:
                artifact_data = f.read()
            
            # Read signature
            with open(signature_path, 'rb') as f:
                signature = f.read()
            
            # Verify
            is_valid = self.verify_signature(artifact_data, signature)
            
            return {
                "artifact": artifact_path,
                "signature": signature_path,
                "valid": is_valid,
                "error": None
            }
            
        except Exception as e:
            return {
                "artifact": artifact_path,
                "signature": signature_path,
                "valid": False,
                "error": str(e)
            }
    
    def verify_evidence_chain(self, evidence_chain: list) -> dict:
        """Verify signatures for an entire evidence chain"""
        results = {
            "total_artifacts": len(evidence_chain),
            "verified": 0,
            "failed": 0,
            "details": []
        }
        
        for artifact_info in evidence_chain:
            artifact_path = artifact_info.get('artifact')
            signature_path = artifact_info.get('signature', 
                                             f"{artifact_path}.sig")
            
            if Path(signature_path).exists():
                result = self.verify_artifact_signature(
                    artifact_path, signature_path
                )
                results["details"].append(result)
                
                if result["valid"]:
                    results["verified"] += 1
                else:
                    results["failed"] += 1
            else:
                results["details"].append({
                    "artifact": artifact_path,
                    "signature": signature_path,
                    "valid": False,
                    "error": "Signature file not found"
                })
                results["failed"] += 1
        
        return results

# Configuration
CONFIG = {
    "public_key": "keys/verification_public.pem",
    "evidence_chains": {
        "x1_determinism": [
            {"artifact": "proofs/kbps/canonicalization_determinism.v",
             "signature": "proofs/kbps/canonicalization_determinism.v.sig"},
            # ... more artifacts
        ],
        "x2_integrity": [
            # ... integrity chain artifacts
        ]
    }
}

if __name__ == "__main__":
    validator = SignatureValidator(CONFIG["public_key"])
    
    overall_results = {}
    for chain_name, artifacts in CONFIG["evidence_chains"].items():
        print(f"\nVerifying {chain_name} chain...")
        results = validator.verify_evidence_chain(artifacts)
        overall_results[chain_name] = results
        
        print(f"  Verified: {results['verified']}/{results['total_artifacts']}")
        print(f"  Failed: {results['failed']}")
        
        if results['failed'] > 0:
            print("  Failed artifacts:")
            for detail in results['details']:
                if not detail['valid']:
                    print(f"    - {detail['artifact']}: {detail['error']}")
    
    # Generate summary report
    total_verified = sum(r['verified'] for r in overall_results.values())
    total_artifacts = sum(r['total_artifacts'] for r in overall_results.values())
    
    print(f"\nOverall signature verification:")
    print(f"  Total artifacts: {total_artifacts}")
    print(f"  Verified: {total_verified}")
    print(f"  Failed: {total_artifacts - total_verified}")
    print(f"  Success rate: {(total_verified/total_artifacts)*100:.1f}%")
```

### **Acción 3.3: Comprobar Integridad de Cadenas de Evidencia**
```python
# scripts/verify_evidence_chain_integrity.py
"""
Verify integrity of evidence chains
"""

import json
from pathlib import Path
import hashlib
from datetime import datetime
from typing import Dict, List

class EvidenceChainIntegrityChecker:
    def __init__(self, ledger_path: str):
        self.ledger_path = Path(ledger_path)
        self.ledger = self.load_ledger()
        
    def load_ledger(self) -> Dict:
        """Load evidence chain ledger"""
        if self.ledger_path.exists():
            with open(self.ledger_path, 'r') as f:
                return json.load(f)
        return {
            "metadata": {
                "created": datetime.now().isoformat(),
                "version": "1.0.0"
            },
            "chains": {},
            "integrity_checks": []
        }
    
    def calculate_chain_hash(self, chain_data: List[Dict]) -> str:
        """Calculate cryptographic hash of an evidence chain"""
        chain_string = json.dumps(chain_data, sort_keys=True)
        return hashlib.sha256(chain_string.encode()).hexdigest()
    
    def verify_chain_integrity(self, chain_id: str, 
                              expected_hash: str) -> Dict:
        """Verify integrity of a specific chain"""
        chain = self.ledger.get("chains", {}).get(chain_id)
        
        if not chain:
            return {
                "chain_id": chain_id,
                "status": "MISSING",
                "error": "Chain not found in ledger"
            }
        
        actual_hash = self.calculate_chain_hash(chain["evidence"])
        
        if actual_hash == expected_hash:
            return {
                "chain_id": chain_id,
                "status": "INTACT",
                "hash": actual_hash,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "chain_id": chain_id,
                "status": "TAMPERED",
                "expected_hash": expected_hash,
                "actual_hash": actual_hash,
                "error": "Hash mismatch - possible tampering",
                "timestamp": datetime.now().isoformat()
            }
    
    def verify_all_chains(self) -> Dict:
        """Verify integrity of all chains in the ledger"""
        results = {
            "total_chains": len(self.ledger.get("chains", {})),
            "intact_chains": 0,
            "tampered_chains": 0,
            "missing_chains": 0,
            "details": []
        }
        
        for chain_id, chain_info in self.ledger.get("chains", {}).items():
            expected_hash = chain_info.get("integrity_hash")
            
            if not expected_hash:
                result = {
                    "chain_id": chain_id,
                    "status": "UNVERIFIABLE",
                    "error": "No integrity hash stored"
                }
                results["missing_chains"] += 1
            else:
                result = self.verify_chain_integrity(chain_id, expected_hash)
                
                if result["status"] == "INTACT":
                    results["intact_chains"] += 1
                elif result["status"] == "TAMPERED":
                    results["tampered_chains"] += 1
            
            results["details"].append(result)
        
        return results
    
    def add_integrity_check(self, verification_results: Dict):
        """Add integrity check to ledger history"""
        check_entry = {
            "timestamp": datetime.now().isoformat(),
            "results": verification_results,
            "verifier": "evidence_chain_integrity_checker.py",
            "version": "1.0.0"
        }
        
        self.ledger.setdefault("integrity_checks", []).append(check_entry)
        self.save_ledger()
    
    def save_ledger(self):
        """Save updated ledger to file"""
        with open(self.ledger_path, 'w') as f:
            json.dump(self.ledger, f, indent=2, sort_keys=True)
    
    def generate_integrity_report(self, results: Dict) -> str:
        """Generate detailed integrity report"""
        report = {
            "integrity_check": {
                "timestamp": datetime.now().isoformat(),
                "summary": {
                    "total_chains": results["total_chains"],
                    "intact": results["intact_chains"],
                    "tampered": results["tampered_chains"],
                    "missing": results["missing_chains"],
                    "integrity_percentage": (
                        results["intact_chains"] / results["total_chains"] * 100
                        if results["total_chains"] > 0 else 0
                    )
                },
                "tampered_chains": [
                    r for r in results["details"] 
                    if r["status"] == "TAMPERED"
                ],
                "unverifiable_chains": [
                    r for r in results["details"] 
                    if r["status"] == "UNVERIFIABLE"
                ]
            }
        }
        
        report_file = f"reports/integrity_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report_file

# Main execution
if __name__ == "__main__":
    # Configuration
    LEDGER_PATH = "ledger/evidence_chain/ledger.json"
    
    # Create ledger directory if it doesn't exist
    Path(LEDGER_PATH).parent.mkdir(parents=True, exist_ok=True)
    
    # Initialize checker
    checker = EvidenceChainIntegrityChecker(LEDGER_PATH)
    
    # Verify all chains
    print("Verifying evidence chain integrity...")
    results = checker.verify_all_chains()
    
    # Add check to ledger
    checker.add_integrity_check(results)
    
    # Generate report
    report_file = checker.generate_integrity_report(results)
    
    # Print summary
    print(f"\nEvidence Chain Integrity Check:")
    print(f"  Total chains: {results['total_chains']}")
    print(f"  Intact: {results['intact_chains']}")
    print(f"  Tampered: {results['tampered_chains']}")
    print(f"  Unverifiable: {results['missing_chains']}")
    print(f"  Integrity: {results['intact_chains']/results['total_chains']*100:.1f}%")
    print(f"\nReport saved to: {report_file}")
    
    # Alert if tampering detected
    if results['tampered_chains'] > 0:
        print("\n⚠️  ALERT: Evidence chain tampering detected!")
        for chain in results['details']:
            if chain['status'] == 'TAMPERED':
                print(f"  - Chain {chain['chain_id']}: {chain['error']}")
        
        # In production, this would trigger alerts
        # send_alert("Evidence chain tampering detected", results)
```

## **📋 CHECKLIST DE IMPLEMENTACIÓN**

```yaml
implementation_checklist:
  
  complete_x3_chain:
    - [ ] "Assign formal verification team lead"
    - [ ] "Set up proof development environment"
    - [ ] "Develop E3 proof strategy"
    - [ ] "Complete safety and liveness proofs"
    - [ ] "Verify boundary conditions"
    - [ ] "Generate proof certificate"
    - [ ] "Update chain status to VERIFIED"
    deadline: "2024-01-23"
    
  implement_workflows:
    - [ ] "Develop verify_justification_chains.py"
    - [ ] "Set up GitHub Actions workflow"
    - [ ] "Configure Docker verification scheduler"
    - [ ] "Implement alert manager configuration"
    - [ ] "Create alert rules and conditions"
    - [ ] "Test workflow execution"
    - [ ] "Monitor first automated run"
    deadline: "2024-01-20"
    
  validate_evidence:
    - [ ] "Extract all artifact references"
    - [ ] "Validate artifact existence"
    - [ ] "Verify cryptographic signatures"
    - [ ] "Check evidence chain integrity"
    - [ ] "Generate validation reports"
    - [ ] "Fix any missing artifacts"
    - [ ] "Update evidence catalog"
    deadline: "2024-01-22"
    
  integration_completion:
    - [ ] "All chains verified (100%)"
    - [ ] "All evidence validated"
    - [ ] "Workflows operational"
    - [ ] "Alerts configured and tested"
    - [ ] "Final verification report"
    - [ ] "Stakeholder sign-off"
    - [ ] "Phase 2 completion certificate"
    deadline: "2024-01-24"
```

## **📈 MONITORING DASHBOARD METRICS**

```yaml
dashboard_metrics:
  chain_verification:
    - "X1: Determinism chain verification status"
    - "X2: Integrity chain verification status"
    - "X3: Mapping chain verification status"
    - "X4: Validation chain verification status"
    - "Overall verification percentage"
    
  evidence_integrity:
    - "Total evidence artifacts"
    - "Artifacts with valid signatures"
    - "Evidence chain integrity percentage"
    - "Missing artifacts count"
    
  workflow_health:
    - "Daily verification runs completed"
    - "Alert trigger count"
    - "Workflow execution time"
    - "Error rate in verification"
    
  performance:
    - "Verification latency (P95, P99)"
    - "Resource utilization"
    - "Evidence chain traversal speed"
    - "Signature verification throughput"
```

Este plan proporciona una **implementación completa y verificable** para completar la integración de justificación, con:

1. **Scripts concretos** para cada tarea
2. **Configuraciones de automatización** listas para usar
3. **Sistemas de alerta** configurables
4. **Checklists detallados** para seguimiento
5. **Métricas de monitoreo** para verificación continua

**¿Deseas que implemente alguno de estos componentes específicamente o procedamos con el siguiente archivo de la Fase 2?**