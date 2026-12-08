"""Check the observed NFL V1 runtime; this does not certify live inputs."""
import importlib
import importlib.metadata as metadata
import json
import platform
import sys
from pathlib import Path
from zoneinfo import ZoneInfo


def check(requirements):
    expected = dict(line.strip().split('==', 1) for line in
                    Path(requirements).read_text(encoding='utf-8').splitlines()
                    if line.strip() and not line.lstrip().startswith('#'))
    expected['artifact_tool_v2'] = '2.8.66'
    observed = {}
    errors = []
    if platform.python_version() != '3.13.5':
        errors.append('Python version differs from verified runtime')
    for name, wanted in expected.items():
        try:
            observed[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            observed[name] = None
        if observed[name] != wanted:
            errors.append(f'{name}: expected {wanted}, observed {observed[name]}')
    for module in ('numpy', 'pandas', 'scipy', 'sklearn', 'joblib', 'openpyxl', 'artifact_tool'):
        try:
            imported = importlib.import_module(module)
            if module == 'artifact_tool':
                for name in ('Workbook', 'SpreadsheetFile'):
                    getattr(imported, name)
        except Exception as exc:
            errors.append(f'{module} import/API check: {type(exc).__name__}: {exc}')
    for zone in ('America/Chicago', 'America/New_York'):
        try:
            ZoneInfo(zone)
        except Exception as exc:
            errors.append(f'{zone}: {exc}')
    return dict(status='RUNTIME_MATCH' if not errors else 'RUNTIME_MISMATCH',
                python=platform.python_version(), platform=platform.platform(),
                expected=expected, observed=observed, errors=errors,
                production_authority=False, wagering_authorized=False)


if __name__ == '__main__':
    report = check(sys.argv[1] if len(sys.argv) > 1 else 'requirements-nfl-v1.txt')
    print(json.dumps(report, indent=2))
    sys.exit(0 if not report['errors'] else 1)
