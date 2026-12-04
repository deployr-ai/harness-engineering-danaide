"""Verifica la fase y marca el backlog solo si cada criterio tiene un test aprobado.

Uso: python .cursor/skills/cerrar-fase/verificar_cierre.py
Ejecuta pytest del entorno activo. Un test se vincula por su nombre test_r<N>_...;
la revisión humana sigue siendo necesaria para verificar el contenido de cada test.
"""
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


def fail(message):
    print(f"NO SE CIERRA: {message}", file=sys.stderr)
    return 1


def main():
    root = Path.cwd()
    branch = subprocess.run(['git', 'branch', '--show-current'], cwd=root, text=True,
                            capture_output=True, check=False)
    key_match = re.search(r'(?<![\w-])MDA-\d+(?!\d)', branch.stdout, re.I)
    if branch.returncode or not key_match:
        return fail('la rama actual no identifica una fase MDA-n')
    key = key_match.group().upper()
    key_re = re.compile(rf'(?<![\w-]){re.escape(key)}(?!\d)', re.I)
    specs = []
    for path in (root / 'specs').glob('*/spec.md'):
        lines = path.read_text(encoding='utf-8').splitlines()[:5]
        if any(key_re.search(line) for line in lines):
            specs.append(path)
    if len(specs) != 1:
        return fail(f'se esperaba un spec de {key}; encontrados: {len(specs)}')
    spec_text = specs[0].read_text(encoding='utf-8')
    numbers = re.findall(r'^\s*[-*]\s*\*\*R(\d+)\.?(?:\*\*)', spec_text, re.M | re.I)
    if not numbers or len(numbers) != len(set(numbers)):
        return fail('no hay criterios R<n> válidos o hay identificadores repetidos')
    expected = {int(n) for n in numbers}
    if not (root / 'tests').is_dir():
        return fail('falta la carpeta tests; criterios sin test: ' + ', '.join(f'R{n}' for n in sorted(expected)))
    with tempfile.TemporaryDirectory(prefix='cierre-fase-') as tmp:
        report = Path(tmp) / 'pytest.xml'
        result = subprocess.run([sys.executable, '-m', 'pytest', 'tests', '-q', f'--junitxml={report}'], cwd=root, check=False)
        if result.returncode != 0 or not report.is_file():
            return fail(f'pytest falló o no produjo reporte (código {result.returncode})')
        try:
            document = ET.parse(report)
        except (ET.ParseError, OSError) as exc:
            return fail(f'reporte de pytest inválido: {exc}')
        passed = set()
        for case in document.iter('testcase'):
            match = re.match(r'test_r(\d+)(?:_|\[|$)', case.get('name', ''), re.I)
            if match and not any(case.find(tag) is not None for tag in ('failure', 'error', 'skipped')):
                passed.add(int(match.group(1)))
        missing = expected - passed
        if missing:
            return fail('sin test aprobado: ' + ', '.join(f'R{n}' for n in sorted(missing)))
    backlog = root / 'specs' / 'backlog.md'
    if not backlog.is_file():
        return fail('falta specs/backlog.md')
    content = backlog.read_text(encoding='utf-8')
    lines = content.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if re.match(r'^\s*- \[ \]', line) and key_re.search(line)]
    if len(matches) != 1:
        return fail(f'se esperaba una casilla abierta de {key}; encontradas: {len(matches)}')
    lines[matches[0]] = re.sub(r'^(\s*- )\[ \]', r'\1[x]', lines[matches[0]], count=1)
    backlog.write_text(''.join(lines), encoding='utf-8', newline='')
    print(f'{key}: pytest aprobado y un test aprobado por criterio; backlog marcado. Revisar los tests antes del PR.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
