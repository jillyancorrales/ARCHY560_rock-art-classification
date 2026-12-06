#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import yaml
import json
import sys

# Read the current fields.yaml
fields_path = "C:\\Users\\jilly\\OneDrive\\Documents\\UW Year 3\\Archaeological Applications of AI\\ARCHY560_rock-art-clafficiation\\research_outline\\fields.yaml"
with open(fields_path, 'r', encoding='utf-8') as f:
    data = yaml.safe_load(f)

print("Original YAML top-level keys:", list(data.keys()) if data else "Empty")

# Convert to the format the validator expects: fields: {category: [{name, ...}]}
new_data = {'fields': {}}

for category in data.get('categories', []):
    cname = category['name']
    field_list = []
    for field in category.get('fields', []):
        field_dict = {}
        for key, value in field.items():
            if key == 'name':
                field_dict['name'] = value
            else:
                field_dict[key] = value
        field_list.append(field_dict)
    new_data['fields'][cname] = field_list

# Write the converted YAML
output_path = "C:\\Users\\jilly\\OneDrive\\Documents\\UW Year 3\\Archaeological Applications of AI\\ARCHY560_rock-art-clafficiation\\research_outline\\fields_converted.yaml"
with open(output_path, 'w', encoding='utf-8') as f:
    yaml.dump(new_data, f, default_flow_style=False, allow_unicode=True)

print(f"Converted YAML written to: {output_path}")

# Verify by reading it back
with open(output_path, 'r', encoding='utf-8') as f:
    verified = yaml.safe_load(f)
print("\nVerification - converted YAML top-level keys:", list(verified.keys()))
print("fields dict keys:", list(verified['fields'].keys()) if 'fields' in verified else "None")
for cat, flist in verified['fields'].items():
    print(f"  {cat}: {len(flist)} fields")
    for fd in flist[:3]:  # Show first 3 fields per category
        print(f"    - {fd.get('name', 'NO NAME')}")