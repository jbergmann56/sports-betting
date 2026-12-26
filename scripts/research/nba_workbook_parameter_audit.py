"""Compare parsed original V27 workbook parameter tables with frozen JSON.

Read-only pure function. Caller supplies retained source text and coefficients.
This does not authenticate workbook bytes or establish training chronology.
"""
import csv
import hashlib
import io
import math
import re


def audit(parsed_text, coefficients, tolerance=1e-12):
    if tolerance != 1e-12:
        raise ValueError('Use the recorded absolute tolerance')
    mapping = {'ML_PARAMETERS': 'moneyline_structural',
               'SPREAD_PARAMETERS': 'spread_structural',
               'TOTAL_PARAMETERS': 'total_structural'}
    pieces = re.split(r'TAB NAME: ([^>]+)>', parsed_text)
    sheets = dict(zip(pieces[1::2], pieces[2::2]))
    columns = ('Imputer_Median', 'Scaler_Mean', 'Scaler_Scale',
               'Coefficient_Standardized')
    result = []
    for tab, model_name in mapping.items():
        body = sheets[tab]
        intercepts = re.findall(r'Intercept = ([+\-]?\d+(?:\.\d+)?(?:[eE][+\-]?\d+)?)', body)
        if len(intercepts) != 1:
            raise ValueError('Missing or ambiguous intercept')
        model = coefficients['models'][model_name]
        differences = [abs(float(intercepts[0]) - model['intercept'])]
        table = []
        for row in csv.reader(io.StringIO(body)):
            if len(row) == 6 and row[0].isdigit() and int(row[0]) >= 3:
                table.append((row[1], [float(x) for x in row[2:]]))
        if [r[0] for r in table] != [r['Feature'] for r in model['features']]:
            raise ValueError('Feature identity, order or coverage mismatch')
        if len(table) != {'ML_PARAMETERS': 11, 'SPREAD_PARAMETERS': 11,
                          'TOTAL_PARAMETERS': 18}[tab]:
            raise ValueError('Unexpected feature count')
        for (name, values), feature in zip(table, model['features']):
            expected = [feature[k] for k in columns]
            if not all(math.isfinite(v) for v in values + expected):
                raise ValueError('Nonfinite parameter')
            if values[2] <= 0 or expected[2] <= 0:
                raise ValueError('Invalid scale')
            differences.extend(abs(a-b) for a, b in zip(values, expected))
        if not all(math.isfinite(d) and d <= tolerance for d in differences):
            raise ValueError('Parameter mismatch')
        result.append(dict(model=model_name, features=len(table),
                           numeric_values_checked=len(differences),
                           max_absolute_difference=max(differences),
                           feature_identity_and_order='PASS', status='PASS'))
    return dict(parsed_text_sha256=hashlib.sha256(parsed_text.encode()).hexdigest(),
                absolute_tolerance=tolerance, models=result,
                total_features=sum(r['features'] for r in result),
                total_numeric_values=sum(r['numeric_values_checked'] for r in result),
                validation_class='PARSED_WORKBOOK_PARAMETER_CONSISTENCY')
