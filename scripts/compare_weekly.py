#!/usr/bin/env python3
"""Compare weekly source cells and styles without modifying either workbook."""
import argparse
import json
from pathlib import Path
from compare_workbooks import inventory, compare


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('previous', type=Path)
    parser.add_argument('workbook', type=Path)
    parser.add_argument('--previous-report-date', required=True)
    parser.add_argument('--report-date', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    previous, a = inventory(args.previous.resolve(), args.output)
    selected, b = inventory(args.workbook.resolve(), args.output)
    differences = compare(a, b)
    result = {'previousReportDate': args.previous_report_date, 'reportDate': args.report_date,
              'previous': previous, 'selected': selected, 'differences': differences,
              'cellChanges': [{'cell': key, 'previous': a['cells'].get(key), 'current': b['cells'].get(key)}
                              for key in differences['differentValuesAndTypes']]}
    (args.output / 'source-comparison.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'records': selected['records'], 'rags': selected['rags'],
                      'differences': {key: len(value) for key, value in differences.items()}}, indent=2))

if __name__ == '__main__':
    main()
