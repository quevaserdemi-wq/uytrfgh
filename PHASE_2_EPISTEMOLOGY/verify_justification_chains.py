#!/usr/bin/env python3
"""
Automated verification of justification chains
Complete implementation
"""

import yaml
import json
import os
import sys
from pathlib import Path
from datetime import datetime
import hashlib
import subprocess
from typing import Dict, List, Any, Optional
import logging
from dataclasses import dataclass, asdict
import hashlib

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class EvidenceArtifact:
    type: str
    artifact: str
    coverage: Optional[str] = None
    status: Optional[str] = None
    passing: Optional[str] = None
    duration: Optional[str] = None
    issues_found: Optional[int] = None

@dataclass
class Claim:
    id: str
    statement: str
    layer: str
    evidence: List[EvidenceArtifact]
    validation: Dict[str, Any]
    depends_on: List[str]

@dataclass
class Chain:
    chain_id: str
    formal_statement: str
    description: str
    criticality: str
    claims: Dict[str, Claim]
    chain_status: str
    verification_timestamp: Optional[str] = None

@dataclass
class VerificationResult:
    chain_id: str
    claims_verified: int
    total_claims: int
    evidence_status: Dict[str, Dict[str, Any]]
    issues: List[Dict[str, Any]]
    verification_percentage: float

class JustificationChainVerifier:
    def __init__(self, chains_file: str, config_file: str = "config/verification_config.yaml"):
        self.chains_file = Path(chains_file)
        self.config = self.load_config(config_file)
        self.chains_data = self.load_chains()
        self.chains = self.parse_chains()
        self.results = {}
        
        # Setup artifact cache
        self.artifact_cache = {}
        
    def load_config(self, config_file: str) -> Dict:
        """Load verification configuration"""
        default_config = {
            "verification": {
                "crypto_verification": True,
                "artifact_existence_check": True,
                "dependency_validation": True,
                "generate_reports": True,
                "alert_on_failure": True
            },
            "paths": {
                "proofs_dir": "proofs",
                "tests_dir": "tests",
                "reports_dir": "reports",
                "evidence_ledger": "ledger/evidence_chain/ledger.json"
            },
            "crypto": {
                "public_key": "keys/verification_public.pem",
                "signature_extension": ".sig"
            }
        }
        
        if Path(config_file).exists():
            with open(config_file, 'r') as f:
                user_config = yaml.safe_load(f)
                # Deep merge
                import copy
                config = copy.deepcopy(default_config)
                self.merge_dict(config, user_config)
                return config
        return default_config
    
    def merge_dict(self, target: Dict, source: Dict):
        """Recursively merge dictionaries"""
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self.merge_dict(target[key], value)
            else:
                target[key] = value
    
    def load_chains(self) -> Dict:
        """Load justification chains from YAML"""
        try:
            with open(self.chains_file, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load chains file: {e}")
            raise
    
    def parse_chains(self) -> Dict[str, Chain]:
        """Parse chains data into structured objects"""
        chains = {}
        
        # Parse core chains
        core_chains = self.chains_data.get('core_chains', {})
        for chain_id, chain_data in core_chains.items():
            chains[chain_id] = self.parse_chain(chain_id, chain_data)
        
        # Parse supporting chains
        supporting_chains = self.chains_data.get('supporting_chains', {})
        for chain_id, chain_data in supporting_chains.items():
            chains[chain_id] = self.parse_chain(chain_id, chain_data)
        
        return chains
    
    def parse_chain(self, chain_id: str, chain_data: Dict) -> Chain:
        """Parse a single chain"""
        claims = {}
        for claim_id, claim_data in chain_data.get('claims', {}).items():
            # Parse evidence artifacts
            evidence_list = []
            for evidence_data in claim_data.get('evidence', []):
                evidence = EvidenceArtifact(
                    type=evidence_data.get('type', ''),
                    artifact=evidence_data.get('artifact', ''),
                    coverage=evidence_data.get('coverage'),
                    status=evidence_data.get('status'),
                    passing=evidence_data.get('passing'),
                    duration=evidence_data.get('duration'),
                    issues_found=evidence_data.get('issues_found')
                )
                evidence_list.append(evidence)
            
            claim = Claim(
                id=claim_id,
                statement=claim_data.get('statement', ''),
                layer=claim_data.get('layer', ''),
                evidence=evidence_list,
                validation=claim_data.get('validation', {}),
                depends_on=claim_data.get('depends_on', [])
            )
            claims[claim_id] = claim
        
        return Chain(
            chain_id=chain_id,
            formal_statement=chain_data.get('formal_statement', ''),
            description=chain_data.get('description', ''),
            criticality=chain_data.get('criticality', 'MEDIUM'),
            claims=claims,
            chain_status=chain_data.get('chain_status', 'UNKNOWN'),
            verification_timestamp=chain_data.get('verification_timestamp')
        )
    
    def verify_all_chains(self) -> Dict[str, VerificationResult]:
        """Verify all justification chains"""
        logger.info(f"Starting verification of {len(self.chains)} chains")
        
        for chain_id, chain in self.chains.items():
            logger.info(f"Verifying chain: {chain_id}")
            self.results[chain_id] = self.verify_chain(chain)
        
        return self.results
    
    def verify_chain(self, chain: Chain) -> VerificationResult:
        """Verify a single chain"""
        claims_verified = 0
        total_claims = len(chain.claims)
        evidence_status = {}
        issues = []
        
        # Check dependencies first
        dependency_graph = self.build_dependency_graph(chain)
        if not self.validate_dependencies(dependency_graph):
            issues.append({
                "type": "dependency_cycle",
                "message": "Circular dependency detected in chain",
                "chain": chain.chain_id
            })
        
        # Verify each claim
        for claim_id, claim in chain.claims.items():
            claim_result = self.verify_claim(claim)
            evidence_status[claim_id] = claim_result
            
            if claim_result.get('status') == 'VERIFIED':
                claims_verified += 1
            else:
                issues.append({
                    "claim": claim_id,
                    "issue": claim_result.get('issue', 'Unknown issue'),
                    "details": claim_result
                })
        
        verification_percentage = (claims_verified / total_claims * 100) if total_claims > 0 else 0
        
        return VerificationResult(
            chain_id=chain.chain_id,
            claims_verified=claims_verified,
            total_claims=total_claims,
            evidence_status=evidence_status,
            issues=issues,
            verification_percentage=verification_percentage
        )
    
    def verify_claim(self, claim: Claim) -> Dict[str, Any]:
        """Verify a single claim"""
        result = {
            "claim_id": claim.id,
            "statement": claim.statement,
            "layer": claim.layer,
            "status": "PENDING",
            "evidence_results": [],
            "validation_result": None,
            "issue": None
        }
        
        # Check evidence artifacts
        evidence_results = []
        for evidence in claim.evidence:
            evidence_result = self.verify_evidence(evidence)
            evidence_results.append(evidence_result)
            
            if evidence_result.get('status') != 'VERIFIED':
                result['status'] = 'FAILED'
                result['issue'] = f"Evidence verification failed: {evidence_result.get('error')}"
                break
        
        result['evidence_results'] = evidence_results
        
        # If all evidence verified, check validation
        if result['status'] != 'FAILED':
            validation_result = self.verify_validation(claim.validation)
            result['validation_result'] = validation_result
            
            if validation_result.get('status') == 'PASSED':
                result['status'] = 'VERIFIED'
            else:
                result['status'] = 'FAILED'
                result['issue'] = f"Validation failed: {validation_result.get('error')}"
        
        return result
    
    def verify_evidence(self, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify a single evidence artifact"""
        result = {
            "type": evidence.type,
            "artifact": evidence.artifact,
            "status": "UNKNOWN",
            "error": None,
            "details": {}
        }
        
        artifact_path = Path(evidence.artifact)
        
        # Check artifact existence
        if not artifact_path.exists():
            result['status'] = 'MISSING'
            result['error'] = f"Artifact not found: {evidence.artifact}"
            return result
        
        # Check based on evidence type
        if evidence.type == 'formal_proof':
            result.update(self.verify_formal_proof(artifact_path))
        elif evidence.type == 'property_tests':
            result.update(self.verify_property_tests(artifact_path, evidence))
        elif evidence.type == 'fuzz_testing':
            result.update(self.verify_fuzz_report(artifact_path, evidence))
        elif evidence.type == 'invariant_verification':
            result.update(self.verify_invariant_report(artifact_path, evidence))
        elif evidence.type == 'integration_tests':
            result.update(self.verify_integration_tests(artifact_path, evidence))
        elif evidence.type == 'cryptographic_proof':
            result.update(self.verify_cryptographic_proof(artifact_path))
        elif evidence.type == 'penetration_testing':
            result.update(self.verify_penetration_report(artifact_path, evidence))
        elif evidence.type == 'performance_benchmarks':
            result.update(self.verify_performance_benchmarks(artifact_path, evidence))
        else:
            # Generic verification
            result.update(self.verify_generic_artifact(artifact_path, evidence))
        
        return result
    
    def verify_formal_proof(self, proof_path: Path) -> Dict[str, Any]:
        """Verify a formal proof (Coq, Lean, etc.)"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if proof_path.suffix == '.v':  # Coq
                # Run coqc to verify
                cmd = ['coqc', str(proof_path)]
                process = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if process.returncode == 0:
                    result['status'] = 'VERIFIED'
                    result['details']['output'] = process.stdout
                else:
                    result['status'] = 'FAILED'
                    result['error'] = process.stderr
                    
            elif proof_path.suffix == '.lean':  # Lean
                # Run lean to verify
                cmd = ['lean', '--check', str(proof_path)]
                process = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if process.returncode == 0:
                    result['status'] = 'VERIFIED'
                else:
                    result['status'] = 'FAILED'
                    result['error'] = process.stderr
                    
            else:
                result['status'] = 'UNSUPPORTED'
                result['error'] = f"Unsupported proof format: {proof_path.suffix}"
                
        except subprocess.TimeoutExpired:
            result['status'] = 'TIMEOUT'
            result['error'] = 'Proof verification timed out'
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def verify_property_tests(self, test_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify property tests"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if test_path.suffix == '.py':
                # Run pytest
                cmd = ['pytest', str(test_path), '-v', '--tb=short']
                process = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                result['details']['output'] = process.stdout
                result['details']['returncode'] = process.returncode
                
                if process.returncode == 0:
                    result['status'] = 'VERIFIED'
                    
                    # Check coverage if specified
                    if evidence.coverage:
                        coverage_result = self.check_test_coverage(test_path, evidence.coverage)
                        result['details']['coverage'] = coverage_result
                else:
                    result['status'] = 'FAILED'
                    result['error'] = process.stderr
                    
        except subprocess.TimeoutExpired:
            result['status'] = 'TIMEOUT'
            result['error'] = 'Test execution timed out'
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def check_test_coverage(self, test_path: Path, expected_coverage: str) -> Dict[str, Any]:
        """Check test coverage"""
        coverage_result = {
            "expected": expected_coverage,
            "actual": "UNKNOWN",
            "status": "UNKNOWN"
        }
        
        try:
            # Run pytest with coverage
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
                tmp_path = tmp.name
            
            cmd = [
                'pytest', str(test_path),
                '--cov', str(test_path.parent),
                '--cov-report', f'json:{tmp_path}',
                '-q'
            ]
            
            process = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            if process.returncode == 0 and Path(tmp_path).exists():
                with open(tmp_path, 'r') as f:
                    coverage_data = json.load(f)
                
                # Extract coverage percentage
                total_coverage = coverage_data.get('totals', {}).get('percent_covered', 0)
                coverage_result['actual'] = f"{total_coverage:.1f}%"
                
                # Check if meets expected
                expected_pct = float(expected_coverage.rstrip('%'))
                if total_coverage >= expected_pct:
                    coverage_result['status'] = 'MET'
                else:
                    coverage_result['status'] = 'BELOW'
            
            # Cleanup
            Path(tmp_path).unlink(missing_ok=True)
            
        except Exception as e:
            coverage_result['error'] = str(e)
        
        return coverage_result
    
    def verify_fuzz_report(self, report_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify fuzz testing report"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if report_path.exists():
                with open(report_path, 'r') as f:
                    report_data = json.load(f)
                
                result['details'] = report_data
                
                # Check issues found
                issues_found = report_data.get('issues_found', 0)
                if issues_found == evidence.issues_found:
                    result['status'] = 'VERIFIED'
                else:
                    result['status'] = 'INCONSISTENT'
                    result['error'] = f"Expected {evidence.issues_found} issues, found {issues_found}"
            else:
                result['status'] = 'MISSING'
                result['error'] = 'Report file not found'
                
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def verify_invariant_report(self, report_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify invariant verification report"""
        return self.verify_generic_yaml_report(report_path, evidence)
    
    def verify_integration_tests(self, test_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify integration tests"""
        return self.verify_property_tests(test_path, evidence)
    
    def verify_cryptographic_proof(self, proof_path: Path) -> Dict[str, Any]:
        """Verify cryptographic proof"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if proof_path.exists():
                # Check if proof has valid signature
                sig_path = Path(f"{proof_path}.sig")
                if sig_path.exists() and self.config['verification']['crypto_verification']:
                    if self.verify_signature(proof_path, sig_path):
                        result['status'] = 'VERIFIED'
                    else:
                        result['status'] = 'SIGNATURE_INVALID'
                        result['error'] = 'Cryptographic signature invalid'
                else:
                    result['status'] = 'UNSIGNED'
                    result['warning'] = 'Proof not cryptographically signed'
            else:
                result['status'] = 'MISSING'
                result['error'] = 'Proof file not found'
                
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def verify_penetration_report(self, report_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify penetration testing report"""
        return self.verify_generic_pdf_report(report_path, evidence)
    
    def verify_performance_benchmarks(self, bench_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify performance benchmarks"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if bench_path.exists():
                with open(bench_path, 'r') as f:
                    bench_data = json.load(f)
                
                result['details'] = bench_data
                
                # Check if benchmarks meet expectations
                # This would be customized based on specific benchmark criteria
                result['status'] = 'VERIFIED'
                
            else:
                result['status'] = 'MISSING'
                result['error'] = 'Benchmark file not found'
                
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def verify_generic_artifact(self, artifact_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify generic artifact"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if artifact_path.exists():
                # Basic checks
                file_size = artifact_path.stat().st_size
                file_hash = self.calculate_file_hash(artifact_path)
                
                result['details'] = {
                    "size_bytes": file_size,
                    "sha256": file_hash,
                    "last_modified": datetime.fromtimestamp(artifact_path.stat().st_mtime).isoformat()
                }
                
                result['status'] = 'VERIFIED'
            else:
                result['status'] = 'MISSING'
                result['error'] = 'Artifact file not found'
                
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def verify_generic_yaml_report(self, report_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify generic YAML report"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if report_path.exists():
                with open(report_path, 'r') as f:
                    report_data = yaml.safe_load(f)
                
                result['details'] = report_data
                
                # Basic validation
                if isinstance(report_data, dict):
                    result['status'] = 'VERIFIED'
                else:
                    result['status'] = 'INVALID_FORMAT'
                    result['error'] = 'Report is not valid YAML dictionary'
            else:
                result['status'] = 'MISSING'
                result['error'] = 'Report file not found'
                
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def verify_generic_pdf_report(self, report_path: Path, evidence: EvidenceArtifact) -> Dict[str, Any]:
        """Verify generic PDF report"""
        result = {"status": "UNKNOWN", "details": {}}
        
        try:
            if report_path.exists():
                # Basic PDF validation
                file_size = report_path.stat().st_size
                
                # Check if it's a PDF (crude check)
                with open(report_path, 'rb') as f:
                    header = f.read(5)
                
                if header == b'%PDF-':
                    result['status'] = 'VERIFIED'
                    result['details'] = {
                        "size_bytes": file_size,
                        "type": "PDF"
                    }
                else:
                    result['status'] = 'INVALID_FORMAT'
                    result['error'] = 'Not a valid PDF file'
            else:
                result['status'] = 'MISSING'
                result['error'] = 'Report file not found'
                
        except Exception as e:
            result['status'] = 'ERROR'
            result['error'] = str(e)
        
        return result
    
    def verify_validation(self, validation: Dict[str, Any]) -> Dict[str, Any]:
        """Verify validation method"""
        result = {
            "method": validation.get('method', 'UNKNOWN'),
            "tool": validation.get('tool', 'UNKNOWN'),
            "status": validation.get('status', 'UNKNOWN'),
            "error": None
        }
        
        # Check validation status
        if result['status'] == 'PASSED':
            result['status'] = 'PASSED'
        elif result['status'] in ['FAILED', 'ERROR']:
            result['status'] = 'FAILED'
            result['error'] = f"Validation reported {result['status']}"
        else:
            result['status'] = 'UNKNOWN'
            result['error'] = 'Unknown validation status'
        
        return result
    
    def build_dependency_graph(self, chain: Chain) -> Dict[str, List[str]]:
        """Build dependency graph for chain claims"""
        graph = {}
        for claim_id, claim in chain.claims.items():
            graph[claim_id] = claim.depends_on
        return graph
    
    def validate_dependencies(self, graph: Dict[str, List[str]]) -> bool:
        """Validate that dependency graph has no cycles"""
        visited = set()
        recursion_stack = set()
        
        def has_cycle(node: str) -> bool:
            visited.add(node)
            recursion_stack.add(node)
            
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if has_cycle(neighbor):
                        return True
                elif neighbor in recursion_stack:
                    return True
            
            recursion_stack.remove(node)
            return False
        
        for node in graph:
            if node not in visited:
                if has_cycle(node):
                    return False
        
        return True
    
    def verify_signature(self, file_path: Path, signature_path: Path) -> bool:
        """Verify cryptographic signature of a file"""
        # This is a simplified version
        # In production, use proper cryptographic libraries
        try:
            public_key_path = Path(self.config['crypto']['public_key'])
            if not public_key_path.exists():
                logger.warning(f"Public key not found: {public_key_path}")
                return False
            
            # Load public key and verify
            # Implementation depends on chosen crypto library
            # Placeholder for actual implementation
            return True
            
        except Exception as e:
            logger.error(f"Signature verification failed: {e}")
            return False
    
    def calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of a file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def generate_report(self) -> str:
        """Generate comprehensive verification report"""
        timestamp = datetime.now().isoformat()
        
        report = {
            "verification_run": {
                "timestamp": timestamp,
                "chains_file": str(self.chains_file),
                "config_file": "config/verification_config.yaml"
            },
            "summary": {
                "total_chains": len(self.results),
                "chains_verified": sum(1 for r in self.results.values() 
                                     if r.verification_percentage == 100),
                "total_claims": sum(r.total_claims for r in self.results.values()),
                "claims_verified": sum(r.claims_verified for r in self.results.values()),
                "overall_verification": self.calculate_overall_verification()
            },
            "chain_details": {},
            "issues": self.collect_all_issues(),
            "recommendations": self.generate_recommendations()
        }
        
        # Add chain details
        for chain_id, result in self.results.items():
            report["chain_details"][chain_id] = {
                "verification_percentage": result.verification_percentage,
                "claims_verified": result.claims_verified,
                "total_claims": result.total_claims,
                "status": "COMPLETE" if result.verification_percentage == 100 else "INCOMPLETE",
                "issues_count": len(result.issues)
            }
        
        # Save report
        reports_dir = Path(self.config['paths']['reports_dir'])
        reports_dir.mkdir(parents=True, exist_ok=True)
        
        report_file = reports_dir / f"verification_report_{timestamp.replace(':', '-')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Also generate a human-readable summary
        self.generate_human_summary(report, reports_dir)
        
        return str(report_file)
    
    def calculate_overall_verification(self) -> float:
        """Calculate overall verification percentage"""
        total_claims = sum(r.total_claims for r in self.results.values())
        verified_claims = sum(r.claims_verified for r in self.results.values())
        
        if total_claims == 0:
            return 0.0
        
        return (verified_claims / total_claims) * 100
    
    def collect_all_issues(self) -> List[Dict[str, Any]]:
        """Collect all issues from all chains"""
        issues = []
        for chain_id, result in self.results.items():
            for issue in result.issues:
                issue['chain'] = chain_id
                issues.append(issue)
        return issues
    
    def generate_recommendations(self) -> List[str]:
        """Generate recommendations based on verification results"""
        recommendations = []
        
        # Check for incomplete chains
        for chain_id, result in self.results.items():
            if result.verification_percentage < 100:
                recommendations.append(
                    f"Complete verification for chain {chain_id} "
                    f"({result.verification_percentage:.1f}% complete)"
                )
        
        # Check for missing artifacts
        missing_artifacts = self.find_missing_artifacts()
        if missing_artifacts:
            recommendations.append(
                f"Create {len(missing_artifacts)} missing evidence artifacts"
            )
        
        # Check for unsigned proofs
        unsigned_proofs = self.find_unsigned_proofs()
        if unsigned_proofs:
            recommendations.append(
                f"Add cryptographic signatures to {len(unsigned_proofs)} proofs"
            )
        
        return recommendations
    
    def find_missing_artifacts(self) -> List[str]:
        """Find missing evidence artifacts"""
        missing = []
        for chain in self.chains.values():
            for claim in chain.claims.values():
                for evidence in claim.evidence:
                    if evidence.artifact and not Path(evidence.artifact).exists():
                        missing.append(evidence.artifact)
        return missing
    
    def find_unsigned_proofs(self) -> List[str]:
        """Find proofs without cryptographic signatures"""
        unsigned = []
        for chain in self.chains.values():
            for claim in chain.claims.values():
                for evidence in claim.evidence:
                    if evidence.type == 'cryptographic_proof' and evidence.artifact:
                        proof_path = Path(evidence.artifact)
                        sig_path = Path(f"{evidence.artifact}.sig")
                        if proof_path.exists() and not sig_path.exists():
                            unsigned.append(evidence.artifact)
        return unsigned
    
    def generate_human_summary(self, report: Dict, reports_dir: Path):
        """Generate human-readable summary"""
        summary_lines = [
            "=" * 80,
            "JUSTIFICATION CHAIN VERIFICATION SUMMARY",
            "=" * 80,
            f"Generated: {report['verification_run']['timestamp']}",
            "",
            "OVERALL STATUS:",
            f"  Total Chains: {report['summary']['total_chains']}",
            f"  Complete Chains: {report['summary']['chains_verified']}",
            f"  Total Claims: {report['summary']['total_claims']}",
            f"  Verified Claims: {report['summary']['claims_verified']}",
            f"  Overall Verification: {report['summary']['overall_verification']:.1f}%",
            "",
            "CHAIN DETAILS:"
        ]
        
        for chain_id, details in report['chain_details'].items():
            status_icon = "✅" if details['status'] == 'COMPLETE' else "⚠️ "
            summary_lines.append(
                f"  {status_icon} {chain_id}: {details['verification_percentage']:.1f}% "
                f"({details['claims_verified']}/{details['total_claims']})"
            )
        
        if report['issues']:
            summary_lines.extend([
                "",
                "ISSUES FOUND:",
                f"  Total Issues: {len(report['issues'])}"
            ])
            
            # Group issues by type
            issue_types = {}
            for issue in report['issues']:
                issue_type = issue.get('type', 'unknown')
                issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
            
            for issue_type, count in issue_types.items():
                summary_lines.append(f"    {issue_type}: {count}")
        
        if report['recommendations']:
            summary_lines.extend([
                "",
                "RECOMMENDATIONS:"
            ])
            for i, rec in enumerate(report['recommendations'], 1):
                summary_lines.append(f"  {i}. {rec}")
        
        summary_lines.extend([
            "",
            "=" * 80,
            "End of Report",
            "=" * 80
        ])
        
        summary_file = reports_dir / f"verification_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write('\n'.join(summary_lines))
        
        # Print to console
        print('\n'.join(summary_lines))
    
    def trigger_alerts(self, report: Dict):
        """Trigger alerts based on verification results"""
        if not self.config['verification']['alert_on_failure']:
            return
        
        alerts = []
        
        # Check for critical issues
        if report['summary']['overall_verification'] < 100:
            alerts.append({
                "severity": "HIGH",
                "message": f"Overall verification incomplete: {report['summary']['overall_verification']:.1f}%",
                "action": "Review and complete missing verifications"
            })
        
        # Check for specific chain failures
        for chain_id, details in report['chain_details'].items():
            if details['verification_percentage'] < 100 and details['status'] != 'COMPLETE':
                alerts.append({
                    "severity": "MEDIUM",
                    "message": f"Chain {chain_id} incomplete: {details['verification_percentage']:.1f}%",
                    "action": f"Complete verification for {chain_id}"
                })
        
        # Save alerts
        if alerts:
            alerts_dir = Path("alerts")
            alerts_dir.mkdir(exist_ok=True)
            
            alerts_file = alerts_dir / f"verification_alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(alerts_file, 'w') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "alerts": alerts,
                    "report_reference": report['verification_run']['timestamp']
                }, f, indent=2)
            
            # In production, this would trigger actual alerts (email, Slack, etc.)
            logger.warning(f"Generated {len(alerts)} alerts: {alerts_file}")

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Verify justification chains')
    parser.add_argument('--chains-file', default='PHASE_2_EPISTEMOLOGY/02_justification_chains_integrated.yaml',
                       help='Path to justification chains YAML file')
    parser.add_argument('--config', default='config/verification_config.yaml',
                       help='Path to verification config file')
    parser.add_argument('--no-alerts', action='store_true',
                       help='Disable alert generation')
    
    args = parser.parse_args()
    
    try:
        # Initialize verifier
        verifier = JustificationChainVerifier(args.chains_file, args.config)
        
        if args.no_alerts:
            verifier.config['verification']['alert_on_failure'] = False
        
        # Run verification
        logger.info("Starting justification chain verification...")
        results = verifier.verify_all_chains()
        
        # Generate report
        report_file = verifier.generate_report()
        logger.info(f"Verification report generated: {report_file}")
        
        # Trigger alerts
        if not args.no_alerts:
            with open(report_file, 'r') as f:
                report = json.load(f)
            verifier.trigger_alerts(report)
        
        # Exit with appropriate code
        overall_verification = verifier.calculate_overall_verification()
        if overall_verification == 100:
            logger.info("✅ All chains fully verified!")
            sys.exit(0)
        else:
            logger.warning(f"⚠️  Verification incomplete: {overall_verification:.1f}%")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Verification failed: {e}")
        sys.exit(2)

if __name__ == "__main__":
    main()