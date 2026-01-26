#!/usr/bin/env python3
"""
Validate that all referenced evidence artifacts exist
"""

import os
import yaml
import json
from pathlib import Path
from datetime import datetime
import hashlib
import sys
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ArtifactInfo:
    chain: str
    claim: str
    artifact: str
    type: str
    exists: bool = False
    size_bytes: Optional[int] = None
    sha256: Optional[str] = None
    last_modified: Optional[str] = None
    error: Optional[str] = None

class EvidenceValidator:
    def __init__(self, chains_file: str, config_file: str = "config/validation_config.yaml"):
        self.chains_file = Path(chains_file)
        self.config = self.load_config(config_file)
        self.artifacts = []
        
    def load_config(self, config_file: str) -> Dict:
        """Load validation configuration"""
        default_config = {
            "validation": {
                "check_existence": True,
                "calculate_hashes": True,
                "check_permissions": True,
                "generate_reports": True
            },
            "paths": {
                "reports_dir": "reports",
                "cache_dir": ".cache/validation"
            }
        }
        
        config_path = Path(config_file)
        if config_path.exists():
            with open(config_path, 'r') as f:
                user_config = yaml.safe_load(f)
                # Merge with defaults
                config = default_config.copy()
                config.update(user_config)
                return config
        return default_config
    
    def extract_artifacts(self) -> List[ArtifactInfo]:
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
                        artifacts.append(ArtifactInfo(
                            chain=chain_id,
                            claim=claim_id,
                            artifact=artifact,
                            type=evidence.get('type', 'unknown')
                        ))
        
        # Extract from supporting chains
        for chain_id, chain in chains.get('supporting_chains', {}).items():
            for claim_id, claim in chain.get('claims', {}).items():
                for evidence in claim.get('evidence', []):
                    artifact = evidence.get('artifact')
                    if artifact:
                        artifacts.append(ArtifactInfo(
                            chain=chain_id,
                            claim=claim_id,
                            artifact=artifact,
                            type=evidence.get('type', 'unknown')
                        ))
        
        self.artifacts = artifacts
        return artifacts
    
    def validate_artifacts(self) -> Dict[str, Any]:
        """Validate all artifacts exist and are accessible"""
        if not self.artifacts:
            self.extract_artifacts()
        
        results = {
            "total_artifacts": len(self.artifacts),
            "existing": 0,
            "missing": 0,
            "details": [],
            "artifact_types": {}
        }
        
        for artifact_info in self.artifacts:
            validated = self.validate_single_artifact(artifact_info)
            results["details"].append(asdict(validated))
            
            if validated.exists:
                results["existing"] += 1
            else:
                results["missing"] += 1
            
            # Track by type
            artifact_type = validated.type
            results["artifact_types"][artifact_type] = results["artifact_types"].get(artifact_type, 0) + 1
        
        results["completeness"] = (results["existing"] / results["total_artifacts"] * 100) \
            if results["total_artifacts"] > 0 else 0
        
        return results
    
    def validate_single_artifact(self, artifact_info: ArtifactInfo) -> ArtifactInfo:
        """Validate a single artifact"""
        artifact_path = Path(artifact_info.artifact)
        
        if not artifact_path.exists():
            artifact_info.error = "Artifact not found"
            return artifact_info
        
        try:
            # Get file stats
            stat = artifact_path.stat()
            artifact_info.exists = True
            artifact_info.size_bytes = stat.st_size
            artifact_info.last_modified = datetime.fromtimestamp(stat.st_mtime).isoformat()
            
            # Calculate hash if configured
            if self.config["validation"]["calculate_hashes"]:
                artifact_info.sha256 = self.calculate_hash(artifact_path)
            
            # Check permissions
            if self.config["validation"]["check_permissions"]:
                if not os.access(artifact_path, os.R_OK):
                    artifact_info.error = "Insufficient read permissions"
            
        except Exception as e:
            artifact_info.error = f"Validation error: {str(e)}"
        
        return artifact_info
    
    def calculate_hash(self, filepath: Path) -> str:
        """Calculate SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        try:
            with open(filepath, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception as e:
            return f"ERROR: {str(e)}"
    
    def generate_validation_report(self, results: Dict) -> str:
        """Generate validation report"""
        timestamp = datetime.now().isoformat()
        
        report = {
            "validation_run": {
                "timestamp": timestamp,
                "chains_file": str(self.chains_file),
                "config": self.config
            },
            "summary": {
                "total_artifacts": results["total_artifacts"],
                "existing": results["existing"],
                "missing": results["missing"],
                "completeness_percentage": results["completeness"]
            },
            "artifact_types": results["artifact_types"],
            "missing_artifacts": [
                a for a in results["details"] if not a["exists"]
            ],
            "artifact_integrity": {
                a["artifact"]: a.get("sha256")
                for a in results["details"] if a.get("sha256") and "ERROR" not in a.get("sha256", "")
            }
        }
        
        # Save report
        reports_dir = Path(self.config["paths"]["reports_dir"])
        reports_dir.mkdir(parents=True, exist_ok=True)
        
        report_file = reports_dir / f"artifact_validation_{timestamp.replace(':', '-')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Generate human-readable summary
        self.generate_human_summary(report, reports_dir)
        
        return str(report_file)
    
    def generate_human_summary(self, report: Dict, reports_dir: Path):
        """Generate human-readable summary"""
        summary_lines = [
            "=" * 80,
            "EVIDENCE ARTIFACT VALIDATION SUMMARY",
            "=" * 80,
            f"Generated: {report['validation_run']['timestamp']}",
            "",
            "OVERALL STATUS:",
            f"  Total Artifacts: {report['summary']['total_artifacts']}",
            f"  Existing: {report['summary']['existing']}",
            f"  Missing: {report['summary']['missing']}",
            f"  Completeness: {report['summary']['completeness_percentage']:.1f}%",
            "",
            "ARTIFACT TYPES:"
        ]
        
        for artifact_type, count in report['artifact_types'].items():
            summary_lines.append(f"  {artifact_type}: {count}")
        
        if report['missing_artifacts']:
            summary_lines.extend([
                "",
                "MISSING ARTIFACTS:"
            ])
            for artifact in report['missing_artifacts']:
                summary_lines.append(
                    f"  - {artifact['artifact']} "
                    f"(Chain: {artifact['chain']}, Claim: {artifact['claim']})"
                )
        
        summary_lines.extend([
            "",
            "=" * 80,
            "End of Report",
            "=" * 80
        ])
        
        summary_file = reports_dir / f"validation_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, 'w') as f:
            f.write('\n'.join(summary_lines))
        
        print('\n'.join(summary_lines))
    
    def create_missing_artifacts_report(self, results: Dict) -> str:
        """Create a report specifically for missing artifacts"""
        missing_artifacts = [a for a in results["details"] if not a["exists"]]
        
        if not missing_artifacts:
            return "No missing artifacts"
        
        report = {
            "missing_artifacts": missing_artifacts,
            "created": datetime.now().isoformat(),
            "priority": "HIGH" if len(missing_artifacts) > 5 else "MEDIUM"
        }
        
        reports_dir = Path(self.config["paths"]["reports_dir"])
        report_file = reports_dir / f"missing_artifacts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        return str(report_file)

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Validate evidence artifacts')
    parser.add_argument('--chains-file', default='PHASE_2_EPISTEMOLOGY/02_justification_chains_integrated.yaml',
                       help='Path to justification chains YAML file')
    parser.add_argument('--config', default='config/validation_config.yaml',
                       help='Path to validation config file')
    parser.add_argument('--generate-tickets', action='store_true',
                       help='Generate tickets for missing artifacts')
    
    args = parser.parse_args()
    
    try:
        validator = EvidenceValidator(args.chains_file, args.config)
        
        logger.info("Extracting artifact references...")
        artifacts = validator.extract_artifacts()
        logger.info(f"Found {len(artifacts)} artifact references")
        
        logger.info("Validating artifacts...")
        results = validator.validate_artifacts()
        
        report_file = validator.generate_validation_report(results)
        logger.info(f"Validation report generated: {report_file}")
        
        if results["missing"] > 0:
            missing_report = validator.create_missing_artifacts_report(results)
            logger.warning(f"Missing artifacts report: {missing_report}")
            
            if args.generate_tickets:
                # This would integrate with ticketing system
                logger.info("Generating tickets for missing artifacts...")
                # generate_tickets(missing_artifacts)
            
            print(f"\n⚠️  Missing artifacts: {results['missing']}")
            sys.exit(1)
        else:
            print(f"\n✅ All artifacts validated successfully!")
            sys.exit(0)
            
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        sys.exit(2)

if __name__ == "__main__":
    main()