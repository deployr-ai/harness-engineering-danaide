"""Verifica la fase y marca el backlog solo si cada criterio tiene un test aprobado.

Uso: python .claude/skills/cerrar-fase/verificar_cierre.py
Un test se vincula por su nombre test_r<N>_...; la revisión humana sigue siendo necesaria para
verificar el contenido de cada test.

En este repo corre con el Python del venv (.venv) contra Postgres del compose
(docker compose up -d db). Si pytest no corre o falla, el verificador
igual lista qué criterios tienen un test con su nombre y cuáles no, y no marca nada.

Se puede volver a correr con la casilla ya marcada: si todo sigue aprobado, sale bien sin tocar
el backlog; si algo ya no pasa, desmarca la casilla de la fase y lo avisa.
"""
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

# Comando de tests. El verificador le agrega --junitxml=<archivo> al final.
# Corre con el Python que ejecuta el script (.venv/Scripts/python) y la base en localhost:5432.
# Con Docker, por ejemplo: ['docker', 'compose', 'run', '--rm', '-v', '{tmp}:/tmp/cierre', 'api',
# 'pytest', 'tests', '-q'] y REPORTE_EN_CONTENEDOR = '/tmp/cierre/pytest.xml'.
COMANDO_TESTS = [sys.executable, '-m', 'pytest', 'tests', '-q']
CARPETA_TESTS = 'tests'
REPORTE_EN_CONTENEDOR = None  # ruta del reporte vista desde el comando, si no corre local

# Un criterio es una línea que empieza con R<n> seguido de punto, dos puntos, guion o negrita:
# «- **R1.** …», «- R1. …», «**R1. Creación:** …», «- **R1 — H4:** …», «R1. …».
CRITERIO = re.compile(r'^\s*(?:[-*]\s+)?(?:\*\*)?R(\d+)(?:\*\*|\s*[.:)–—-])', re.M | re.I)
TEST_POR_NOMBRE = re.compile(r'^\s*(?:async\s+)?def\s+test_r(\d+)(?:_|\()', re.M | re.I)


def fail(message):
    print(f"NO SE CIERRA: {message}", file=sys.stderr)
    return 1


def lista(numeros):
    return ', '.join(f'R{n}' for n in sorted(numeros)) or 'ninguno'


def tests_por_nombre(carpeta):
    """Criterios que tienen al menos un test con su id en el nombre (sin correrlos)."""
    encontrados = set()
    for archivo in carpeta.rglob('test*.py'):
        texto = archivo.read_text(encoding='utf-8', errors='ignore')
        encontrados.update(int(n) for n in TEST_POR_NOMBRE.findall(texto))
    return encontrados


def controles(root, key, key_re):
    """Devuelve None si la fase cumple todo, o el motivo por el que no se cierra."""
    specs = []
    for path in (root / 'specs').glob('*/spec.md'):
        lines = path.read_text(encoding='utf-8').splitlines()[:5]
        if any(key_re.search(line) for line in lines):
            specs.append(path)
    if len(specs) != 1:
        return f'se esperaba un spec de {key}; encontrados: {len(specs)}'
    numbers = CRITERIO.findall(specs[0].read_text(encoding='utf-8'))
    if not numbers or len(numbers) != len(set(numbers)):
        return 'no hay criterios R<n> válidos o hay identificadores repetidos'
    expected = {int(n) for n in numbers}
    carpeta = root / CARPETA_TESTS
    if not carpeta.is_dir():
        return f'falta la carpeta {CARPETA_TESTS}; criterios sin test: {lista(expected)}'
    con_nombre = tests_por_nombre(carpeta) & expected
    detalle = f'con test por nombre: {lista(con_nombre)}; sin test: {lista(expected - con_nombre)}'
    with tempfile.TemporaryDirectory(prefix='cierre-fase-') as tmp:
        report = Path(tmp) / 'pytest.xml'
        destino = REPORTE_EN_CONTENEDOR or str(report)
        comando = [parte.replace('{tmp}', tmp) for parte in COMANDO_TESTS] + [f'--junitxml={destino}']
        try:
            result = subprocess.run(comando, cwd=root, check=False)
        except OSError as exc:
            return f'no se pudo correr los tests ({exc}). Sin correr: {detalle}'
        if result.returncode != 0 or not report.is_file():
            return (f'los tests fallaron o no produjeron reporte (código {result.returncode}). '
                    f'Sin correr: {detalle}')
        try:
            document = ET.parse(report)
        except (ET.ParseError, OSError) as exc:
            return f'reporte de pytest inválido: {exc}'
        passed = set()
        for case in document.iter('testcase'):
            match = re.match(r'test_r(\d+)(?:_|\[|$)', case.get('name', ''), re.I)
            if match and not any(case.find(tag) is not None for tag in ('failure', 'error', 'skipped')):
                passed.add(int(match.group(1)))
        missing = expected - passed
        if missing:
            return f'sin test aprobado: {lista(missing)}'
    return None


def casillas(lines, key_re, marca):
    """Índices de las líneas del backlog de la fase con la casilla en el estado indicado."""
    patron = re.compile(rf'^\s*- \[{marca}\]', re.I)
    return [i for i, line in enumerate(lines) if patron.match(line) and key_re.search(line)]


def escribir(backlog, lines):
    backlog.write_text(''.join(lines), encoding='utf-8', newline='')


def main():
    root = Path.cwd()
    branch = subprocess.run(['git', 'branch', '--show-current'], cwd=root, text=True,
                            capture_output=True, check=False)
    key_match = re.search(r'(?<![\w-])MDA-\d+(?!\d)', branch.stdout, re.I)
    if branch.returncode or not key_match:
        return fail('la rama actual no identifica una fase MDA-n')
    key = key_match.group().upper()
    key_re = re.compile(rf'(?<![\w-]){re.escape(key)}(?!\d)', re.I)
    backlog = root / 'specs' / 'backlog.md'
    lines = backlog.read_text(encoding='utf-8').splitlines(keepends=True) if backlog.is_file() else []
    abiertas = casillas(lines, key_re, ' ')
    cerradas = casillas(lines, key_re, 'x')

    motivo = controles(root, key, key_re)
    if motivo:
        if len(cerradas) == 1 and not abiertas:
            i = cerradas[0]
            lines[i] = re.sub(r'^(\s*- )\[x\]', r'\1[ ]', lines[i], count=1, flags=re.I)
            escribir(backlog, lines)
            motivo += f'. La casilla de {key} estaba marcada y quedó desmarcada en specs/backlog.md'
        return fail(motivo)

    if not backlog.is_file():
        return fail('falta specs/backlog.md')
    if len(abiertas) + len(cerradas) != 1:
        return fail(f'se esperaba una casilla de {key} en el backlog; encontradas: '
                    f'{len(abiertas)} abiertas y {len(cerradas)} marcadas')
    if cerradas:
        print(f'{key}: ya estaba cerrada y sigue con pytest aprobado y un test aprobado por criterio; '
              'backlog sin cambios.')
        return 0
    i = abiertas[0]
    lines[i] = re.sub(r'^(\s*- )\[ \]', r'\1[x]', lines[i], count=1)
    escribir(backlog, lines)
    print(f'{key}: pytest aprobado y un test aprobado por criterio; backlog marcado. Revisar los tests antes del PR.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
