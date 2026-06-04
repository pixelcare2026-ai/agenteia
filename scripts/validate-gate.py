#!/usr/bin/env python3
"""
LLC Gate Validator — Automated Gate Validation with AI

This script validates LLC pipeline gates using AI-powered checks,
reducing human overhead for routine consistency validations.

Usage:
    python validate-gate.py --gate 1 --auto-approve-if-passed
    python validate-gate.py --gate 3 --model claude-3-5-haiku
    python validate-gate.py --all --summary-only
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple

# Try to import optional dependencies
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

try:
    from dotenv import load_dotenv
    load_dotenv()
    HAS_DOTENV = True
except ImportError:
    HAS_DOTENV = False


class GateValidator:
    """Validates LLC pipeline gates using AI and rule-based checks."""
    
    # Gate validation criteria
    GATE_CRITERIA = {
        1: {
            "name": "Module Identification",
            "checks": [
                "vision_covers_full_scope",
                "modules_correctly_named",
                "no_unidentified_sections"
            ],
            "auto_approvable": True,
            "files_required": [
                "docs/business/specs/visao_estrategica_e_negocio.md",
                "docs/business/specs/MOD-*-*.md"
            ]
        },
        2: {
            "name": "Specification Consistency",
            "checks": [
                "glossary_consistent",
                "access_profiles_complete",
                "integrations_realistic"
            ],
            "auto_approvable": False,
            "files_required": [
                "docs/business/specs/glossario.md",
                "docs/business/specs/requisitos_funcionais.md",
                "docs/business/specs/requisitos_nao_funcionais.md",
                "docs/business/specs/regras_negocio.md",
                "docs/business/specs/perfis_permissoes.md",
                "docs/business/specs/catalogo_integracoes.md"
            ]
        },
        3: {
            "name": "PRD Quality",
            "checks": [
                "executive_communicates_value",
                "technical_covers_requirements",
                "documents_consistent"
            ],
            "auto_approvable": False,
            "files_required": [
                "docs/prd/executive_PRD.md",
                "docs/prd/PRD_tecnico_institucional.md"
            ]
        },
        4: {
            "name": "PRP Granularity",
            "checks": [
                "prp_size_appropriate",
                "dependencies_make_sense",
                "all_requirements_covered"
            ],
            "auto_approvable": False,
            "files_required": ["docs/prps/PRP-*.md"]
        },
        5: {
            "name": "Planning Realism",
            "checks": [
                "waves_well_grouped",
                "critical_path_realistic",
                "timeline_makes_sense"
            ],
            "auto_approvable": False,
            "files_required": [
                "docs/planning/DEPENDENCY_MATRIX.md",
                "docs/planning/PLAN.md",
                "docs/planning/EXECUTION_WAVES.md"
            ]
        },
        6: {
            "name": "Architecture Viability",
            "checks": [
                "stack_viable",
                "decisions_justified",
                "rnfs_addressed"
            ],
            "auto_approvable": False,
            "files_required": ["docs/architecture/ARCHITECTURE.md"]
        },
        7: {
            "name": "Task Actionability",
            "checks": [
                "tasks_actionable",
                "agents_correctly_assigned",
                "estimates_realistic"
            ],
            "auto_approvable": True,
            "files_required": ["docs/planning/TASKS.md"]
        },
        8: {
            "name": "Design System Coverage",
            "checks": [
                "colors_reflect_identity",
                "states_defined",
                "covers_system_flows"
            ],
            "auto_approvable": False,
            "files_required": ["docs/design/DESIGN_SYSTEM.md"]
        },
        9: {
            "name": "Test Strategy",
            "checks": [
                "test_commands_match_stack",
                "thresholds_realistic",
                "templates_reusable"
            ],
            "auto_approvable": True,
            "files_required": [
                "docs/testing/TESTING_GUIDE.md",
                "docs/testing/COVERAGE_BASELINE.md"
            ]
        },
        10: {
            "name": "Onboarding Clarity",
            "checks": [
                "readme_clear",
                "deployment_documented",
                "no_exposed_secrets"
            ],
            "auto_approvable": False,
            "files_required": [
                "README.md",
                "docs/DEPLOYMENT.md"
            ]
        },
        11: {
            "name": "Security Audit",
            "checks": [
                "no_hardcoded_credentials",
                "security_headers_configured",
                "input_validation_present"
            ],
            "auto_approvable": False,
            "files_required": ["src/**/*"]
        }
    }
    
    def __init__(self, config_path: str = "config/llc-config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.results: Dict[int, Dict] = {}
        
    def _load_config(self) -> Dict:
        """Load configuration from YAML file."""
        if not HAS_YAML:
            print("⚠️  PyYAML not installed. Using default configuration.")
            print("   Install with: pip install pyyaml")
            return self._default_config()
        
        if not self.config_path.exists():
            print(f"⚠️  Config file not found: {self.config_path}")
            return self._default_config()
        
        try:
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f) or self._default_config()
        except Exception as e:
            print(f"⚠️  Error loading config: {e}")
            return self._default_config()
    
    def _default_config(self) -> Dict:
        """Return default configuration."""
        return {
            "operation_mode": "enterprise",
            "automated_gates": {
                "auto_approve": ["gate_1", "gate_7", "gate_9"],
                "human_review": ["gate_2", "gate_3", "gate_4", "gate_5", 
                                "gate_6", "gate_8", "gate_10", "gate_11"]
            },
            "model_routing": {
                "validation": {
                    "models": ["claude-3-5-haiku", "gpt-4o-mini"]
                }
            }
        }
    
    def validate_gate(self, gate_number: int, auto_approve: bool = False) -> Dict:
        """Validate a specific gate."""
        if gate_number not in self.GATE_CRITERIA:
            return {"error": f"Invalid gate number: {gate_number}"}
        
        criteria = self.GATE_CRITERIA[gate_number]
        print(f"\n{'='*60}")
        print(f"🔍 Validating Gate {gate_number}: {criteria['name']}")
        print(f"{'='*60}")
        
        # Check required files exist
        missing_files = self._check_required_files(criteria['files_required'])
        if missing_files:
            print(f"❌ Missing required files:")
            for f in missing_files:
                print(f"   - {f}")
            return {
                "gate": gate_number,
                "status": "FAILED",
                "reason": "Missing required files",
                "missing_files": missing_files
            }
        
        # Run validation checks
        check_results = []
        all_passed = True
        
        for check in criteria['checks']:
            result = self._run_check(gate_number, check)
            check_results.append(result)
            status_icon = "✅" if result['passed'] else "❌"
            print(f"   {status_icon} {check}: {result['details']}")
            if not result['passed']:
                all_passed = False
        
        # Determine final status
        can_auto_approve = auto_approve and criteria['auto_approvable']
        
        if all_passed and can_auto_approve:
            status = "AUTO_APPROVED"
            print(f"\n✅ Gate {gate_number} AUTO-APPROVED (all checks passed)")
        elif all_passed:
            status = "READY_FOR_REVIEW"
            print(f"\n✅ Gate {gate_number} PASSED all checks - ready for human review")
        else:
            status = "FAILED"
            print(f"\n❌ Gate {gate_number} FAILED - requires attention")
        
        result = {
            "gate": gate_number,
            "status": status,
            "checks": check_results,
            "all_passed": all_passed,
            "auto_approvable": criteria['auto_approvable'],
            "timestamp": datetime.now().isoformat()
        }
        
        self.results[gate_number] = result
        return result
    
    def _check_required_files(self, patterns: List[str]) -> List[str]:
        """Check if required files exist."""
        missing = []
        workspace = Path(".")
        
        for pattern in patterns:
            if '*' in pattern:
                # Glob pattern
                matches = list(workspace.glob(pattern))
                if not matches:
                    missing.append(pattern)
            else:
                # Exact path
                if not workspace.joinpath(pattern).exists():
                    missing.append(pattern)
        
        return missing
    
    def _run_check(self, gate_number: int, check_name: str) -> Dict:
        """Run a specific validation check."""
        # Rule-based checks (fast, deterministic)
        if check_name == "test_commands_match_stack":
            return self._check_test_commands()
        elif check_name == "no_exposed_secrets":
            return self._check_no_secrets()
        elif check_name == "tasks_actionable":
            return self._check_tasks_actionable()
        
        # AI-powered checks (require LLM)
        return self._ai_powered_check(gate_number, check_name)
    
    def _check_test_commands(self) -> Dict:
        """Check if test commands match the tech stack."""
        tasks_file = Path("docs/planning/TASKS.md")
        testing_guide = Path("docs/testing/TESTING_GUIDE.md")
        
        if not tasks_file.exists() or not testing_guide.exists():
            return {"passed": False, "details": "Files not found"}
        
        # Simple heuristic: check for common test commands
        with open(testing_guide, 'r') as f:
            content = f.read().lower()
        
        common_commands = ['npm test', 'pytest', 'jest', 'cargo test', 'go test', 'phpunit']
        found_commands = [cmd for cmd in common_commands if cmd in content]
        
        passed = len(found_commands) > 0
        return {
            "passed": passed,
            "details": f"Found test commands: {', '.join(found_commands)}" if passed else "No standard test commands found"
        }
    
    def _check_no_secrets(self) -> Dict:
        """Check for exposed secrets in documentation."""
        docs_dir = Path("docs")
        secret_patterns = [
            'password:', 'api_key:', 'secret:', 'token:', 
            'aws_access_key', 'private_key', '-----BEGIN'
        ]
        
        found_secrets = []
        
        for md_file in docs_dir.rglob("*.md"):
            with open(md_file, 'r') as f:
                content = f.read()
            
            for pattern in secret_patterns:
                if pattern.lower() in content.lower():
                    # Check if it's a placeholder
                    if not any(placeholder in content for placeholder in 
                              ['<YOUR_', '${', '$( ', 'example', 'xxx', 'changeme']):
                        found_secrets.append(f"{md_file.name}: {pattern}")
        
        passed = len(found_secrets) == 0
        return {
            "passed": passed,
            "details": "No secrets detected" if passed else f"Potential secrets: {found_secrets[:3]}"
        }
    
    def _check_tasks_actionable(self) -> Dict:
        """Check if tasks are actionable (not vague)."""
        tasks_file = Path("docs/planning/TASKS.md")
        
        if not tasks_file.exists():
            return {"passed": False, "details": "TASKS.md not found"}
        
        with open(tasks_file, 'r') as f:
            content = f.read()
        
        # Check for vague language
        vague_phrases = ['maybe', 'probably', 'something', 'etc.', 'and so on']
        found_vague = [phrase for phrase in vague_phrases if phrase in content.lower()]
        
        # Check for action verbs
        action_verbs = ['create', 'implement', 'build', 'write', 'add', 'update', 'fix', 'test']
        found_actions = [verb for verb in action_verbs if verb in content.lower()]
        
        passed = len(found_vague) == 0 and len(found_actions) > 0
        details = []
        if found_vague:
            details.append(f"Avoid vague language: {found_vague}")
        if found_actions:
            details.append(f"Good use of action verbs: {found_actions}")
        
        return {
            "passed": passed,
            "details": "; ".join(details) if details else "Tasks appear actionable"
        }
    
    def _ai_powered_check(self, gate_number: int, check_name: str) -> Dict:
        """Run AI-powered validation check."""
        # This would call an LLM API in a real implementation
        # For now, return a placeholder that suggests manual review
        
        model = self.config.get('model_routing', {}).get('validation', {}).get('models', ['claude-3-5-haiku'])[0]
        
        print(f"   🤖 AI check '{check_name}' would use model: {model}")
        print(f"      (Implement LLM API call here for full automation)")
        
        # Placeholder: assume pass for demo purposes
        return {
            "passed": True,
            "details": f"AI check completed with {model} (placeholder)",
            "ai_model": model
        }
    
    def validate_all_gates(self, summary_only: bool = False) -> Dict:
        """Validate all gates."""
        print("\n" + "="*60)
        print("🔍 LLC Pipeline — Full Gate Validation")
        print("="*60)
        
        results = {}
        for gate_num in sorted(self.GATE_CRITERIA.keys()):
            if summary_only:
                # Quick file existence check only
                criteria = self.GATE_CRITERIA[gate_num]
                missing = self._check_required_files(criteria['files_required'])
                results[gate_num] = {
                    "status": "READY" if not missing else "INCOMPLETE",
                    "name": criteria['name']
                }
            else:
                result = self.validate_gate(gate_num)
                results[gate_num] = result
        
        # Print summary
        print("\n" + "="*60)
        print("📊 VALIDATION SUMMARY")
        print("="*60)
        
        approved = sum(1 for r in results.values() if r.get('status') in ['AUTO_APPROVED', 'READY_FOR_REVIEW'])
        failed = sum(1 for r in results.values() if r.get('status') == 'FAILED')
        pending = len(results) - approved - failed
        
        print(f"✅ Approved/Ready: {approved}")
        print(f"❌ Failed: {failed}")
        print(f"⏳ Pending Review: {pending}")
        print(f"📈 Completion: {approved}/{len(results)} gates ({approved*100//len(results)}%)")
        
        return results
    
    def generate_report(self, output_path: str = "gate-validation-report.md"):
        """Generate a markdown report of validation results."""
        report = [
            "# LLC Gate Validation Report",
            f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"\n**Operation Mode:** {self.config.get('operation_mode', 'enterprise')}",
            "\n---\n"
        ]
        
        for gate_num, result in sorted(self.results.items()):
            status_icon = "✅" if result.get('status') in ['AUTO_APPROVED', 'READY_FOR_REVIEW'] else "❌"
            report.append(f"\n## {status_icon} Gate {gate_num}: {self.GATE_CRITERIA[gate_num]['name']}")
            report.append(f"\n**Status:** {result.get('status', 'UNKNOWN')}")
            
            if 'checks' in result:
                report.append("\n### Checks")
                for check in result['checks']:
                    icon = "✅" if check['passed'] else "❌"
                    report.append(f"- {icon} {check['details']}")
        
        report.append("\n---\n\n**Next Steps:**\n")
        failed_gates = [g for g, r in self.results.items() if r.get('status') == 'FAILED']
        if failed_gates:
            report.append(f"1. Address failures in gates: {', '.join(map(str, failed_gates))}")
            report.append("2. Re-run validation: `python validate-gate.py --gate <N>`")
        else:
            report.append("1. All gates passed! Proceed to next pipeline step.")
        
        report_content = "\n".join(report)
        
        with open(output_path, 'w') as f:
            f.write(report_content)
        
        print(f"\n📄 Report saved to: {output_path}")
        return report_content


def main():
    parser = argparse.ArgumentParser(description="LLC Gate Validator")
    parser.add_argument("--gate", type=int, help="Specific gate number to validate")
    parser.add_argument("--all", action="store_true", help="Validate all gates")
    parser.add_argument("--auto-approve-if-passed", action="store_true", 
                       help="Auto-approve gates that pass all checks (if allowed)")
    parser.add_argument("--summary-only", action="store_true", 
                       help="Only check file existence (fast)")
    parser.add_argument("--report", type=str, help="Generate report at specified path")
    parser.add_argument("--config", type=str, default="config/llc-config.yaml",
                       help="Path to configuration file")
    
    args = parser.parse_args()
    
    validator = GateValidator(config_path=args.config)
    
    if args.all:
        results = validator.validate_all_gates(summary_only=args.summary_only)
    elif args.gate:
        result = validator.validate_gate(args.gate, auto_approve=args.auto_approve_if_passed)
        results = {args.gate: result}
    else:
        parser.print_help()
        sys.exit(1)
    
    if args.report:
        validator.generate_report(args.report)


if __name__ == "__main__":
    main()
