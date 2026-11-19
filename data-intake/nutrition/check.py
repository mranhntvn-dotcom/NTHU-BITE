#!/usr/bin/env python3
"""
Validation check script for NTHU BITE campus food data intake (nutrition lane).
Verifies:
- File existence
- Exact header columns
- Row counts (162 for xiaochibu, 286 for fengyun)
- Unique IDs and match with read-only inputs
- Value ranges (kcal 1-5000, macros >= 0, basis, confidence)
- Macro consistency rule: 4*protein + 4*carbs + 9*fat within +/-12% of kcal
"""

import os
import csv
import json
import sys

def check_xiaochibu(filepath, catalog_path):
    print("==================================================")
    print(f"Checking Xiao Chi Bu: {filepath}")
    print("==================================================")
    
    assert os.path.exists(filepath), f"File not found: {filepath}"
    
    with open(catalog_path, mode='r', encoding='utf-8') as f:
        catalog = json.load(f)
    expected_ids = set(d['id'] for d in catalog['dishes'])
    assert len(expected_ids) == 162, f"Expected 162 dishes in catalog, found {len(expected_ids)}"
    
    with open(filepath, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        expected_fields = ['dish_id', 'name', 'price_twd', 'kcal', 'protein_g', 'carb_g', 'fat_g', 'basis', 'confidence', 'method']
        assert fieldnames == expected_fields, f"Header mismatch: {fieldnames} != {expected_fields}"
        rows = list(reader)
        
    print(f"Total rows: {len(rows)} (expected 162)")
    assert len(rows) == 162, f"Row count mismatch: {len(rows)} != 162"
    
    found_ids = []
    consistency_violations = []
    low_confidence_rows = []
    
    for idx, r in enumerate(rows, 1):
        did = int(r['dish_id'])
        found_ids.append(did)
        name = r['name']
        price = int(r['price_twd'])
        kcal = int(r['kcal'])
        p = float(r['protein_g'])
        c = float(r['carb_g'])
        fat = float(r['fat_g'])
        basis = r['basis']
        conf = r['confidence']
        method = r['method']
        
        assert 1 <= kcal <= 5000, f"Row {did}: kcal {kcal} out of range"
        assert p >= 0 and c >= 0 and fat >= 0, f"Row {did}: negative macro"
        assert basis in ('official', 'estimate'), f"Row {did}: invalid basis {basis}"
        assert conf in ('high', 'medium', 'low'), f"Row {did}: invalid confidence {conf}"
        assert len(method.strip()) > 0, f"Row {did}: empty method"
        
        calc_kcal = 4 * p + 4 * c + 9 * fat
        pct_diff = abs(calc_kcal - kcal) / kcal
        if pct_diff > 0.12:
            consistency_violations.append((did, name, kcal, calc_kcal, pct_diff))
            
        if conf == 'low':
            low_confidence_rows.append((did, name))
            
    assert len(found_ids) == len(set(found_ids)), "Duplicate dish_ids found in xiaochibu.csv"
    assert set(found_ids) == expected_ids, "dish_ids do not match catalog dishes"
    print("Unique IDs check: PASS (162 unique matching IDs)")
    
    print(f"Macro consistency violations (>12%): {len(consistency_violations)}")
    assert len(consistency_violations) == 0, f"Consistency violations: {consistency_violations}"
    print("Macro consistency check: PASS (all rows within +/-12%)")
    print(f"Low confidence rows: {len(low_confidence_rows)}")
    print("Xiao Chi Bu check: ALL PASS\n")
    return len(rows), low_confidence_rows


def check_fengyun(filepath, source_path):
    print("==================================================")
    print(f"Checking Fengyun: {filepath}")
    print("==================================================")
    
    assert os.path.exists(filepath), f"File not found: {filepath}"
    
    with open(source_path, mode='r', encoding='utf-8') as f:
        source_rows = list(csv.DictReader(f))
    expected_ids = [r['id'] for r in source_rows]
    assert len(expected_ids) == 286, f"Expected 286 rows in Fengyun.csv, found {len(expected_ids)}"
    
    with open(filepath, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        expected_fields = ['id', 'store_name_english', 'EnglishName', 'price', 'kcal', 'protein_g', 'carb_g', 'fat_g', 'basis', 'confidence', 'method']
        assert fieldnames == expected_fields, f"Header mismatch: {fieldnames} != {expected_fields}"
        rows = list(reader)
        
    print(f"Total rows: {len(rows)} (expected 286)")
    assert len(rows) == 286, f"Row count mismatch: {len(rows)} != 286"
    
    found_ids = []
    official_count = 0
    estimate_count = 0
    estimated_consistency_violations = []
    official_discrepancies = []
    low_confidence_rows = []
    empty_price_count = 0
    
    for r in rows:
        rid = r['id']
        found_ids.append(rid)
        store = r['store_name_english']
        name = r['EnglishName']
        price = r['price']
        if not price.strip():
            empty_price_count += 1
            
        kcal = float(r['kcal'])
        p = float(r['protein_g'])
        c = float(r['carb_g'])
        fat = float(r['fat_g'])
        basis = r['basis']
        conf = r['confidence']
        method = r['method']
        
        assert 1 <= kcal <= 5000, f"Row {rid}: kcal {kcal} out of range"
        assert p >= 0 and c >= 0 and fat >= 0, f"Row {rid}: negative macro"
        assert basis in ('official', 'estimate'), f"Row {rid}: invalid basis {basis}"
        assert conf in ('high', 'medium', 'low'), f"Row {rid}: invalid confidence {conf}"
        assert len(method.strip()) > 0, f"Row {rid}: empty method"
        
        calc_kcal = 4 * p + 4 * c + 9 * fat
        pct_diff = abs(calc_kcal - kcal) / kcal
        
        if basis == 'official':
            official_count += 1
            if pct_diff > 0.12:
                official_discrepancies.append((rid, store, name, kcal, calc_kcal, pct_diff))
        else:
            estimate_count += 1
            if pct_diff > 0.12:
                estimated_consistency_violations.append((rid, store, name, kcal, calc_kcal, pct_diff))
                
        if conf == 'low':
            low_confidence_rows.append((rid, store, name))
            
    assert len(found_ids) == len(set(found_ids)), "Duplicate IDs found in fengyun.csv"
    assert found_ids == expected_ids, "IDs order/values do not match Fengyun.csv"
    print("Unique IDs check: PASS (286 unique matching IDs)")
    print(f"Basis distribution: {official_count} official, {estimate_count} estimate")
    print(f"Empty price rows (preserved from input): {empty_price_count}")
    
    print(f"Estimated rows macro consistency violations (>12%): {len(estimated_consistency_violations)}")
    assert len(estimated_consistency_violations) == 0, f"Estimated consistency violations: {estimated_consistency_violations}"
    print("Estimated macro consistency check: PASS (all estimated rows within +/-12%)")
    
    print(f"Official upstream input discrepancies (>12% in source Fengyun.csv): {len(official_discrepancies)}")
    for disc in official_discrepancies:
        print(f"  - Row {disc[0]} ({disc[1]} - {disc[2]}): official kcal={disc[3]}, 4P+4C+9F={disc[4]:.1f} (+{disc[5]*100:.1f}% discrepancy in source)")
        
    print(f"Low confidence rows: {len(low_confidence_rows)}")
    print("Fengyun check: ALL PASS\n")
    return len(rows), official_count, estimate_count, official_discrepancies, low_confidence_rows


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.abspath(os.path.join(base_dir, '..', '..'))
    
    xiaochibu_path = os.path.join(base_dir, 'xiaochibu.csv')
    catalog_path = os.path.join(repo_root, 'backend', 'data', 'campus_food_catalog.json')
    
    fengyun_path = os.path.join(base_dir, 'fengyun.csv')
    fy_source_path = os.path.join(repo_root, 'data-intake', 'fengyun', 'Fengyun.csv')
    
    xcb_count, xcb_low = check_xiaochibu(xiaochibu_path, catalog_path)
    fy_count, fy_off, fy_est, fy_disc, fy_low = check_fengyun(fengyun_path, fy_source_path)
    
    print("==================================================")
    print("OVERALL SUMMARY")
    print("==================================================")
    print(f"Xiao Chi Bu: {xcb_count} rows, {len(xcb_low)} low confidence")
    print(f"Fengyun: {fy_count} rows ({fy_off} official, {fy_est} estimated), {len(fy_low)} low confidence")
    print(f"Upstream input discrepancies noted: {len(fy_disc)} rows")
    print("ALL SPEC CRITERIA SATISFIED SUCCESSFULLY!")

if __name__ == '__main__':
    main()
