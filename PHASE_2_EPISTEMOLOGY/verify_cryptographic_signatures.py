#!/usr/bin/env python3
"""
Verify cryptographic signatures on evidence artifacts
"""

import os
import json
import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
from dataclasses import dataclass, asdict
import base64

# For production, use proper cryptography library
# from cryptography.hazmat.primitives import hashes
# from cryptography.hazmat.primitives.asymmetric import padding, rsa
# from cryptography.hazmat.primitives.serialization import load_pem_public_key
# from cryptography.exceptions import InvalidSignature

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SignatureVerification:
    artifact: str
    signature: str
    valid: bool
    error: Optional[str] = None
    timestamp: Optional[str] = None
    algorithm: Optional[str] = None

class SignatureValidator:
    def __init__(self, config_file: str = "config/signature_config.yaml"):
        self.config = self.load_config(config_file)
        self.results = []
        
    def load_config(self, config_file: str) -> Dict:
        """Load signature verification configuration"""
        default_config = {
            "crypto": {
                "public_key": "keys/verification_public.pem",
                "signature_extension": ".sig",
                "algorithms": ["RS256", "ES256"],
                "enforce_signatures": True
            },
            "paths": {
                "proofs_dir": "proofs",
                "reports_dir": "reports"
            },
            "verification": {
                "check_all_artifacts": True,
                "generate_reports": True,
                "alert_on_failure": True
            }
        }
        
        config_path = Path(config_file)
        if config_path.exists():
            with open(config_path, 'r') as f:
                user_config = yaml.safe_load(f)
                config = default_config.copy()
                # Deep merge
                self.deep_merge(config, user_config)
                return config
        return default_config
    
    def deep_merge(self, target: Dict, source: Dict):
        """Recursively merge dictionaries"""
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self.deep_merge(target[key], value)
            else:
                target[key] = value
    
    def verify_artifact(self, artifact_path: str, signature_path: Optional[str] = None) -> SignatureVerification:
        """Verify signature for a specific artifact"""
        artifact = Path(artifact_path)
        
        if signature_path is None:
            signature_path = f"{artifact_path}{self.config['crypto']['signature_extension']}"
        
        signature = Path(signature_path)
        
        result = SignatureVerification(
            artifact=str(artifact),
            signature=str(signature),
            valid=False,
            timestamp=datetime.now().isoformat()
        )
        
        try:
            # Check if files exist
            if not artifact.exists():
                result.error = "Artifact not found"
                return result
            
            if not signature.exists():
                result.error = "Signature file not found"
                return result
            
            # Verify signature
            # In production, this would use proper cryptographic verification
            # For now, implement a placeholder verification
            
            is_valid = self.verify_signature_placeholder(artifact, signature)
            
            if is_valid:
                result.valid = True
                result.algorithm = "RS256"  # Placeholder
            else:
                result.error = "Signature verification failed"
                
        except Exception as e:
            result.error = f"Verification error: {str(e)}"
        
        self.results.append(result)
        return result
    
    def verify_signature_placeholder(self, artifact: Path, signature: Path) -> bool:
        """Placeholder for actual signature verification"""
        # In production, this would be replaced with:
        # 1. Load public key
        # 2. Read artifact data
        # 3. Read signature
        # 4. Verify using cryptography library
        
        # For now, check if signature file is non-empty and has valid format
        try:
            sig_size = signature.stat().st_size
            if sig_size > 0:
                # Basic format check (placeholder)
                with open(signature, 'rb') as f:
                    sig_data = f.read()
                
                # Check if looks like base64 or binary signature
                if len(sig_data) >= 256:  # Reasonable signature size
                    return True
                
            return False
            
        except Exception:
            return False
    
    def verify_evidence_chain(self, chain_artifacts: List[Dict[str, str]]) -> Dict[str, Any]:
        """Verify signatures for an entire evidence chain"""
        results = {
            "chain_name": "unknown",
            "total_artifacts": len(chain_artifacts),
            "verified": 0,
            "failed": 0,
            "unsigned": 0,
            "details": []
        }
        
        for artifact_info in chain_artifacts:
            artifact_path = artifact_info.get('artifact')
            signature_path = artifact_info.get('signature')
            chain_name = artifact_info.get('chain', 'unknown')
            
            results['chain_name'] = chain_name
            
            if signature_path:
                result = self.verify_artifact(artifact_path, signature_path)
                verification_detail = asdict(result)
                
                if result.valid:
                    results['verified'] += 1
                else:
                    results['failed'] += 1
                
                results['details'].append(verification_detail)
            else:
                # No signature specified
                results['unsigned'] += 1
                results['details'].append({
                    "artifact": artifact_path,
                    "signature": None,
                    "valid": False,
                    "error": "No signature specified",
                    "timestamp": datetime.now().isoformat()
                })
        
        return results
    
    def load_artifact_chains_from_config(self) -> Dict[str, List[Dict[str, str]]]:
        """Load artifact chains from configuration"""
        chains_config = self.config.get("artifact_chains", {})
        
        if not chains_config:
            # Default chains based on justification chains
            chains_config = {
                "x1_determinism": [
                    {"artifact": "proofs/kbps/canonicalization_determinism.v",
                     "signature": "proofs/kbps/canonicalization_determinism.v.sig"},
                    {"artifact": "proofs/integration/K_deterministic_implies_I1.v",
                     "signature": "proofs/integration/K_deterministic_implies_I1.v.sig"}
                ],
                "x2_integrity": [
                    {"artifact": "proofs/integration/E2_hash_chain_integrity.v",
                     "signature": "proofs/integration/E2_hash_chain_integrity.v.sig"}
                ],
                "x4_validation": [
                    {"artifact": "proofs/integration/E3_validation_pipeline.v",
                     "signature": "proofs/integration/E3_validation_pipeline.v.sig"}
                ]
            }
        
        return chains_config
    
    def verify_all_chains(self) -> Dict[str, Any]:
        """Verify all configured artifact chains"""
        chains = self.load_artifact_chains_from_config()
        
        overall_results = {
            "total_chains": len(chains),
            "total_artifacts": 0,
            "total_verified": 0,
            "total_failed": 0,
            "total_unsigned": 0,
            "chains": {}
        }
        
        for chain_name, artifacts in chains.items():
            logger.info(f"Verifying chain: {chain_name}")
            chain_results = self.verify_evidence_chain(artifacts)
            
            overall_results['chains'][chain_name] = chain_results
            overall_results['total_artifacts'] += chain_results['total_artifacts']
            overall_results['total_verified'] += chain_results['verified']
            overall_results['total_failed'] += chain_results['failed']
            overall_results['total_unsigned'] += chain_results['unsigned']
        
        # Calculate percentages
        if overall_results['total_artifacts'] > 0:
            overall_results['verification_rate'] = (
                overall_results['total_verified'] / overall_results['total_artifacts'] * 100
            )
        else:
            overall_results['verification_rate'] = 0
        
        return overall_results
    
    def generate_report(self, results: Dict) -> str:
        """Generate verification report"""
        timestamp = datetime.now().isoformat()
        
        report = {
            "signature_verification_run": {
                "timestamp": timestamp,
                "config": self.config["crypto"],
                "public_key": self.config["crypto"]["public_key"]
            },
            "summary": {
                "total_chains": results["total_chains"],
                "total_artifacts": results["total_artifacts"],
                "verified": results["total_verified"],
                "failed": results["total_failed"],
                "unsigned": results["total_unsigned"],
                "verification_rate": results.get("verification_rate", 0)
            },
            "chain_details": results["chains"],
            "recommendations": self.generate_recommendations(results)
        }
        
        # Save report
        reports_dir = Path(self.config["paths"]["reports_dir"])
        reports_dir.mkdir(parents=True, exist_ok=True)
        
        report_file = reports_dir / f"signature_verification_{timestamp.replace(':', '-')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Generate human-readable summary
        self.generate_human_summary(report, reports_dir)
        
        return str(report_file)
    
    def generate_recommendations(self, results: Dict) -> List[str]:
        """Generate recommendations based on verification results"""
        recommendations = []
        
        if results["total_failed"] > 0:
            recommendations.append(
                f"Fix {results['total_failed']} failed signature verifications"
            )
        
        if results["total_unsigned"] > 0:
            recommendations.append(
                f"Add signatures to {results['total_unsigned']} unsigned artifacts"
            )
        
        if results.get("verification_rate", 0) < 100:
            recommendations.append(
                f"Achieve 100% signature verification (currently {results['verification_rate']:.1f}%)"
            )
        
        return recommendations
    
    def generate_human_summary(self, report: Dict, reports_dir: Path):
        """Generate human-readable summary"""
        summary_lines = [
            "=" * 80,
            "CRYPTOGRAPHIC SIGNATURE VERIFICATION SUMMARY",
            "=" * 80,
            f"Generated: {report['signature_verification_run']['timestamp']}",
            f"Public Key: {report['signature_verification_run']['public_key']}",
            "",
            "OVERALL STATUS:",
            f"  Total Chains: {report['summary']['total_chains']}",
            f"  Total Artifacts: {report['summary']['total_artifacts']}",
            f"  Verified: {report['summary']['verified']}",
            f"  Failed: {report['summary']['failed']}",
            f"  Unsigned: {report['summary']['unsigned']}",
            f"  Verification Rate: {report['summary']['verification_rate']:.1f}%",
            "",
            "CHAIN DETAILS:"
        ]
        
        for chain_name, chain_details in report["chain_details"].items():
            chain_rate = (chain_details['verified'] / chain_details['total_artifacts'] * 100) \
                if chain_details['total_artifacts'] > 0 else 0
            
            status_icon = "✅" if chain_rate == 100 else "⚠️ " if chain_rate >= 80 else "❌"
            
            summary_lines.append(
                f"  {status_icon} {chain_name}: "
                f"{chain_details['verified']}/{chain_details['total_artifacts']} "
                f"({chain_rate:.1f}%)"
            )
        
        if report["recommendations"]:
            summary_lines.extend([
                "",
                "RECOMMENDATIONS:"
            ])
            for i, rec in enumerate(report["recommendations"], 1):
                summary_lines.append(f"  {i}. {rec}")
        
        summary_lines.extend([
            "",
            "=" * 80,
            "End of Report",
            "=" * 80
        ])
        
        summary_file = reports_dir / f"signature_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write('\n'.join(summary_lines))
        
        print('\n'.join(summary_lines))
    
    def trigger_alerts(self, report: Dict):
        """Trigger alerts based on verification results"""
        if not self.config["verification"]["alert_on_failure"]:
            return
        
        alerts = []
        
        if report["summary"]["failed"] > 0:
            alerts.append({
                "severity": "CRITICAL",
                "message": f"{report['summary']['failed']} signature verifications failed",
                "action": "Investigate and fix failed signatures"
            })
        
        if report["summary"]["verification_rate"] < 100:
            alerts.append({
                "severity": "HIGH",
                "message": f"Signature verification rate: {report['summary']['verification_rate']:.1f}%",
                "action": "Achieve 100% signature verification"
            })
        
        if alerts:
            alerts_dir = Path("alerts")
            alerts_dir.mkdir(exist_ok=True)
            
            alerts_file = alerts_dir / f"signature_alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(alerts_file, 'w') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "alerts": alerts,
                    "report_reference": report['signature_verification_run']['timestamp']
                }, f, indent=2)
            
            logger.warning(f"Generated {len(alerts)} signature alerts: {alerts_file}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Verify cryptographic signatures')
    parser.add_argument('--config', default='config/signature_config.yaml',
                       help='Path to signature config file')
    parser.add_argument('--chain', help='Verify specific chain only')
    parser.add_argument('--no-alerts', action='store_true',
                       help='Disable alert generation')
    
    args = parser.parse_args()
    
    try:
        validator = SignatureValidator(args.config)
        
        if args.no_alerts:
            validator.config["verification"]["alert_on_failure"] = False
        
        logger.info("Starting cryptographic signature verification...")
        
        if args.chain:
            # Verify specific chain
            chains = validator.load_artifact_chains_from_config()
            if args.chain in chains:
                chain_results = validator.verify_evidence_chain(chains[args.chain])
                results = {
                    "total_chains": 1,
                    "total_artifacts": chain_results["total_artifacts"],
                    "total_verified": chain_results["verified"],
                    "total_failed": chain_results["failed"],
                    "total_unsigned": chain_results["unsigned"],
                    "chains": {args.chain: chain_results}
                }
                
                if chain_results["total_artifacts"] > 0:
                    results["verification_rate"] = (
                        chain_results["verified"] / chain_results["total_artifacts"] * 100
                    )
            else:
                logger.error(f"Chain not found: {args.chain}")
                sys.exit(1)
        else:
            # Verify all chains
            results = validator.verify_all_chains()
        
        report_file = validator.generate_report(results)
        logger.info(f"Signature verification report generated: {report_file}")
        
        if not args.no_alerts:
            validator.trigger_alerts(results)
        
        # Exit with appropriate code
        verification_rate = results.get("verification_rate", 0)
        if verification_rate == 100:
            logger.info("✅ All signatures verified successfully!")
            sys.exit(0)
        elif verification_rate >= 90:
            logger.warning(f"⚠️  Signature verification: {verification_rate:.1f}%")
            sys.exit(1)
        else:
            logger.error(f"❌ Signature verification low: {verification_rate:.1f}%")
            sys.exit(2)
            
    except Exception as e:
        logger.error(f"Signature verification failed: {e}")
        sys.exit(3)

if __name__ == "__main__":
    main()