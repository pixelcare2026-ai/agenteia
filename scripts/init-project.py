#!/usr/bin/env python3
"""
LLC Project Initializer — Interactive Setup Wizard

This script helps users initialize a new LLC project with guided setup,
reducing the learning curve for new users.

Usage:
    python init-project.py
    python init-project.py --mode rapid --name my-mvp
"""

import argparse
import os
import shutil
import subprocess
from pathlib import Path
from datetime import datetime


class LLCInitializer:
    """Interactive initializer for LLC projects."""
    
    MODES = {
        "enterprise": {
            "description": "Full 11-gate pipeline for regulated/mission-critical projects",
            "gates": list(range(1, 12)),
            "recommended_for": ["Healthcare", "Finance", "Government", "Enterprise"]
        },
        "standard": {
            "description": "Grouped gates (3 review points) for commercial projects",
            "gates": [3, 6, 10],
            "recommended_for": ["Startups", "SaaS", "E-commerce"]
        },
        "rapid": {
            "description": "Minimal gates for MVPs and PoCs",
            "gates": [3, 6, 10],
            "skip_steps": [1, 2, 4, 5, 7, 8, 9],
            "recommended_for": ["MVPs", "Hackathons", "Internal Tools", "PoCs"]
        }
    }
    
    def __init__(self):
        self.project_name = None
        self.mode = "enterprise"
        self.target_dir = Path(".")
        
    def run_wizard(self):
        """Run interactive setup wizard."""
        print("\n" + "="*60)
        print("🚀 LLC Project Initializer")
        print("="*60)
        print("\nThis wizard will help you set up a new LLC project.\n")
        
        # Get project name
        default_name = self.target_dir.name
        self.project_name = input(f"Project name [{default_name}]: ").strip() or default_name
        print(f"   → Project: {self.project_name}")
        
        # Select operation mode
        print("\n📋 Select Operation Mode:")
        print("-" * 40)
        for i, (mode_key, mode_info) in enumerate(self.MODES.items(), 1):
            print(f"{i}. {mode_key.upper()}")
            print(f"   {mode_info['description']}")
            print(f"   Best for: {', '.join(mode_info['recommended_for'])}")
            print()
        
        while True:
            choice = input("Choose mode [1-3] (default: 1): ").strip() or "1"
            if choice in ["1", "2", "3"]:
                modes_list = list(self.MODES.keys())
                self.mode = modes_list[int(choice) - 1]
                break
            print("Invalid choice. Enter 1, 2, or 3.")
        
        print(f"   → Mode: {self.mode.upper()} ({self.MODES[self.mode]['description']})")
        
        # Confirm AI client
        print("\n🤖 AI Client Detection:")
        ai_clients = self._detect_ai_clients()
        if ai_clients:
            print(f"   Detected: {', '.join(ai_clients)}")
            selected = input("Use detected client? [Y/n]: ").strip().lower()
            if selected != 'n':
                self.ai_client = ai_clients[0]
            else:
                self.ai_client = self._select_ai_client()
        else:
            print("   No AI clients detected. You'll need to configure one.")
            self.ai_client = self._select_ai_client()
        
        print(f"   → AI Client: {self.ai_client}")
        
        # Initialize project
        print("\n" + "="*60)
        print("⚙️  Initializing Project...")
        print("="*60)
        
        self._create_structure()
        self._copy_templates()
        self._setup_ai_skills()
        self._create_config()
        self._generate_readme()
        
        print("\n" + "="*60)
        print("✅ Project Initialized Successfully!")
        print("="*60)
        
        self._show_next_steps()
    
    def _detect_ai_clients(self) -> list:
        """Detect installed AI clients."""
        clients = []
        
        # Check for Claude Code
        if Path.home().joinpath(".claude").exists():
            clients.append("Claude Code")
        
        # Check for Cursor
        if Path.home().joinpath(".cursor").exists():
            clients.append("Cursor")
        
        # Check for opencode
        if Path.home().joinpath(".opencode").exists():
            clients.append("opencode")
        
        # Check CLI tools
        try:
            result = subprocess.run(["which", "codex"], capture_output=True, text=True)
            if result.returncode == 0:
                clients.append("Codex CLI")
        except:
            pass
        
        return clients
    
    def _select_ai_client(self) -> str:
        """Let user select AI client."""
        clients = [
            "Claude Code",
            "Cursor",
            "opencode",
            "Codex CLI",
            "GitHub Copilot CLI",
            "Other (manual config)"
        ]
        
        print("\nAvailable AI Clients:")
        for i, client in enumerate(clients, 1):
            print(f"  {i}. {client}")
        
        while True:
            choice = input("Select client [1-6] (default: 1): ").strip() or "1"
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(clients):
                    return clients[idx]
            except:
                pass
            print("Invalid choice.")
    
    def _create_structure(self):
        """Create project directory structure."""
        print("\n📁 Creating directory structure...")
        
        directories = [
            "docs/business/ingestion",
            "docs/business/ingestion/converted",
            "docs/business/specs",
            "docs/prd",
            "docs/prps",
            "docs/planning",
            "docs/architecture",
            "docs/design",
            "docs/testing",
            "docs/skills",
            "docs/specs",
            "config",
            "scripts",
            "mocks/data",
            "mocks/handlers",
        ]
        
        for dir_path in directories:
            full_path = self.target_dir / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            print(f"   ✓ {dir_path}")
    
    def _copy_templates(self):
        """Copy template files from docs/ to project."""
        print("\n📄 Copying templates...")
        
        # In a real implementation, this would copy from a template directory
        # For now, we'll create placeholder files
        
        templates = [
            ("docs/business/specs/visao_estrategica_e_negocio.md", "# Visão Estratégica e Negócio\n\n[Preencher após Step 0.5]"),
            ("docs/prd/executive_PRD.md", "# Executive PRD\n\n[Preencher após Step 2]"),
            ("docs/architecture/ARCHITECTURE.md", "# Architecture Decision Record\n\n[Preencher após Step 5]"),
            ("docs/design/DESIGN_SYSTEM.md", "# Design System\n\n[Preencher após Step 7]"),
            ("docs/testing/TESTING_GUIDE.md", "# Testing Guide\n\n[Preencher após Step 9]"),
        ]
        
        for template_path, content in templates:
            full_path = self.target_dir / template_path
            with open(full_path, 'w') as f:
                f.write(content)
            print(f"   ✓ {template_path}")
    
    def _setup_ai_skills(self):
        """Setup AI skills for the selected client."""
        print(f"\n🔧 Setting up skills for {self.ai_client}...")
        
        skill_mappings = {
            "Claude Code": ".claude/skills",
            "Cursor": ".cursor/skills",
            "opencode": ".opencode/skills",
            "Codex CLI": ".codex/skills",
            "GitHub Copilot CLI": ".github/copilot/skills",
        }
        
        if self.ai_client in skill_mappings:
            skill_dir = self.target_dir / skill_mappings[self.ai_client]
            skill_dir.mkdir(parents=True, exist_ok=True)
            
            # Create symlinks to docs/skills
            source_skills = self.target_dir / "docs" / "skills"
            if source_skills.exists():
                for skill_file in source_skills.glob("*.md"):
                    link_path = skill_dir / skill_file.name
                    if not link_path.exists():
                        try:
                            link_path.symlink_to(skill_file)
                            print(f"   ✓ Linked {skill_file.name}")
                        except:
                            # Fallback: copy instead of symlink
                            shutil.copy(skill_file, link_path)
                            print(f"   ✓ Copied {skill_file.name}")
    
    def _create_config(self):
        """Create project configuration."""
        print("\n⚙️  Creating configuration...")
        
        config_content = f"""# LLC Project Configuration

**Project:** {self.project_name}
**Mode:** {self.mode}
**Created:** {datetime.now().strftime('%Y-%m-%d')}

## Operation Mode: {self.mode.upper()}

{self.MODES[self.mode]['description']}

**Gates:** {self.MODES[self.mode]['gates']}
"""
        
        if 'skip_steps' in self.MODES[self.mode]:
            config_content += f"\n**Skipped Steps:** {self.MODES[self.mode]['skip_steps']}\n"
        
        config_path = self.target_dir / "config" / "project-config.md"
        with open(config_path, 'w') as f:
            f.write(config_content)
        print(f"   ✓ config/project-config.md")
    
    def _generate_readme(self):
        """Generate project README."""
        print("\n📝 Generating README...")
        
        readme_content = f"""# {self.project_name}

**Generated by LLC Initializer** | {datetime.now().strftime('%Y-%m-%d')}

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Git
- AI Client: {self.ai_client}

### Setup

```bash
# Install Python dependencies
pip install docling pyyaml

# Configure your AI client
# See docs/skills/README.md for instructions
```

### Running the Pipeline

```bash
# Step 0.1: Convert documents to Markdown
python scripts/llc-step-0-1.md

# Validate gates
python scripts/validate-gate.py --gate 1

# Run full validation
python scripts/validate-gate.py --all
```

## 📋 Operation Mode: {self.mode.upper()}

{self.MODES[self.mode]['description']}

**Recommended for:** {', '.join(self.MODES[self.mode]['recommended_for'])}

## 📚 Documentation

- [`LLC_GUIDE.md`](LLC_GUIDE.md) — Complete pipeline guide
- [`llc-pipeline-design.md`](llc-pipeline-design.md) — Methodology overview
- [`docs/`](docs/) — All templates and specifications

## 🔧 Configuration

- [`config/llc-config.yaml`](config/llc-config.yaml) — Model routing & automation
- [`config/project-config.md`](config/project-config.md) — Project-specific settings

## 📊 Pipeline Status

| Step | Status | Gate |
|------|--------|------|
| 0.1 Conversion | ⏳ Pending | - |
| 0.5 Vision | ⏳ Pending | 👤 |
| 1 Specs | ⏳ Pending | 👤 |
| 2 PRDs | ⏳ Pending | 👤 |
| 3 PRPs | ⏳ Pending | 👤 |
| 4 Planning | ⏳ Pending | 👤 |
| 5 Architecture | ⏳ Pending | 👤 |
| 6 Tasks | ⏳ Pending | 👤 |
| 7 Design System | ⏳ Pending | 👤 |
| 8 Mocks | ⏳ Pending | 👤 |
| 9 Testing | ⏳ Pending | 👤 |
| 10 Docs | ⏳ Pending | 👤 |
| 11 Execution | ⏳ Pending | - |

---

**Next Step:** Add business documents to `docs/business/ingestion/` and run Step 0.1.
"""
        
        readme_path = self.target_dir / "README.md"
        with open(readme_path, 'w') as f:
            f.write(readme_content)
        print(f"   ✓ README.md")
    
    def _show_next_steps(self):
        """Show recommended next steps."""
        print("\n📌 Next Steps:\n")
        print("1. Add business documents to `docs/business/ingestion/`")
        print("   - PDFs, DOCX, PPTX, HTML, TXT files")
        print("   - Meeting transcripts, manuals, regulations")
        print()
        print("2. Install Docling:")
        print("   ```bash")
        print("   pip install docling")
        print("   ```")
        print()
        print("3. Run Step 0.1 (Document Conversion):")
        print("   ```bash")
        print("   # In your AI client:")
        print("   Execute a skill docs/skills/llc-step-0-1.md")
        print("   ```")
        print()
        print("4. Validate Gate 1:")
        print("   ```bash")
        print("   python scripts/validate-gate.py --gate 1 --auto-approve-if-passed")
        print("   ```")
        print()
        print(f"📖 Read the full guide: `LLC_GUIDE.md`")
        print()


def main():
    parser = argparse.ArgumentParser(description="LLC Project Initializer")
    parser.add_argument("--mode", type=str, choices=["enterprise", "standard", "rapid"],
                       help="Operation mode (skips wizard)")
    parser.add_argument("--name", type=str, help="Project name")
    parser.add_argument("--dir", type=str, help="Target directory")
    parser.add_argument("--no-wizard", action="store_true", 
                       help="Skip interactive wizard")
    
    args = parser.parse_args()
    
    initializer = LLCInitializer()
    
    if args.dir:
        initializer.target_dir = Path(args.dir)
        initializer.target_dir.mkdir(parents=True, exist_ok=True)
    
    if args.no_wizard or (args.mode and args.name):
        # Non-interactive mode
        if args.name:
            initializer.project_name = args.name
        else:
            initializer.project_name = initializer.target_dir.name
        
        if args.mode:
            initializer.mode = args.mode
        
        initializer._create_structure()
        initializer._copy_templates()
        initializer._setup_ai_skills()
        initializer._create_config()
        initializer._generate_readme()
        
        print("\n✅ Project initialized successfully!")
        initializer._show_next_steps()
    else:
        # Interactive wizard
        initializer.run_wizard()


if __name__ == "__main__":
    main()
