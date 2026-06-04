#!/usr/bin/env python3
"""
Compose Skill - LLC v2.0

Combina o base_skill.md com skills específicas para gerar prompts completos.
Resolve o problema de manutenção de templates (Item 2) ao centralizar regras globais.

Uso:
    python scripts/compose-skill.py <skill_file> [output_file]
    
Exemplo:
    python scripts/compose-skill.py skills/architect.md skills/architect_composed.md
"""

import sys
import os
import re
from pathlib import Path

BASE_SKILL_PATH = Path(__file__).parent.parent / "skills" / "base_skill.md"
INCLUDE_PATTERN = re.compile(r'<!--\s*INCLUDE:\s*([\w\-\.]+)\s*-->')

def load_file(path: Path) -> str:
    """Carrega conteúdo de arquivo."""
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    return path.read_text(encoding='utf-8')

def compose_skill(skill_path: Path, output_path: Path = None) -> str:
    """
    Compõe uma skill injetando o base_skill.md onde houver tag INCLUDE.
    
    Args:
        skill_path: Caminho para a skill específica
        output_path: Caminho para salvar o resultado (opcional)
    
    Returns:
        Conteúdo composto da skill
    """
    # Carrega base e skill específica
    base_content = load_file(BASE_SKILL_PATH)
    skill_content = load_file(skill_path)
    
    # Verifica se há tag de include na skill
    if '<!-- INCLUDE: base_skill.md -->' in skill_content:
        # Substitui a tag pelo conteúdo base
        composed = skill_content.replace('<!-- INCLUDE: base_skill.md -->', base_content)
    else:
        # Se não houver tag, prepende o base automaticamente
        composed = f"{base_content}\n\n---\n\n{skill_content}"
    
    # Salva se output_path foi especificado
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(composed, encoding='utf-8')
        print(f"✅ Skill composta salva em: {output_path}")
    
    return composed

def batch_compose(skills_dir: Path, output_dir: Path = None):
    """Compõe todas as skills de um diretório."""
    if not skills_dir.exists():
        print(f"❌ Diretório não encontrado: {skills_dir}")
        return
    
    skill_files = list(skills_dir.glob("*.md"))
    if not skill_files:
        print(f"⚠️ Nenhuma skill .md encontrada em {skills_dir}")
        return
    
    print(f"🔧 Compondo {len(skill_files)} skills...")
    
    for skill_file in skill_files:
        if skill_file.name == "base_skill.md":
            continue  # Pula o base
        
        if output_dir:
            output_path = output_dir / skill_file.name
            compose_skill(skill_file, output_path)
        else:
            # Compose in-place (apenas valida)
            try:
                compose_skill(skill_file)
                print(f"  ✓ {skill_file.name}")
            except Exception as e:
                print(f"  ✗ {skill_file.name}: {e}")
    
    print(f"\n✅ Composição concluída!")

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ["--help", "-h"]:
        print(__doc__)
        print("\nModos de uso:")
        print("  1. Composição única:")
        print("     python compose-skill.py skills/architect.md [output.md]")
        print("  2. Composição em lote:")
        print("     python compose-skill.py --batch skills/ [output_dir/]")
        sys.exit(0)
    
    if sys.argv[1] == "--batch":
        skills_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("skills")
        output_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else None
        batch_compose(skills_dir, output_dir)
    else:
        skill_path = Path(sys.argv[1])
        output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else None
        compose_skill(skill_path, output_path)

if __name__ == "__main__":
    main()
