#!/usr/bin/env python3
"""
Generate markdown report from archaeological publication JSON results.
Reads all JSON files from the results directory, uses fields.yaml for structure,
and produces a markdown report with TOC and detailed content.
"""

import json
import os
import re
import yaml

# Configuration
TOPIC = "Central Asian Bronze Age Rock Art Publications"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
FIELDS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "research_outline", "fields.yaml")
REPORT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "report.md")

# Category mapping (bidirectional)
CATEGORY_MAPPING = {
    "Basic Info": ["basic_info", "Basic Info"],
    "Geographic & Site Context": ["geographic_site_context", "Geographic & Site Context"],
    "Chronology": ["chronology", "Chronology"],
    "Rock Art Corpus": ["rock_art_corpus", "Rock Art Corpus"],
    "Spatial Analysis": ["spatial_analysis", "Spatial Analysis"],
    "Pattern & Iconographic Analysis": ["pattern_iconographic_analysis", "Pattern & Iconographic Analysis"],
    "Methodology & Data": ["methodology_data", "Methodology & Data"],
    "Theoretical Framework": ["theoretical_framework", "Theoretical Framework"],
    "Significance & Gaps": ["significance_gaps", "Significance & Gaps"],
}

# Fields to display in TOC (show besides item name)
TOC_SUMMARY_FIELDS = ["year", "total_figures", "period", "country"]

# Internal fields to filter out
INTERNAL_FIELDS = {"_source_file", "uncertain"}


def slugify(name):
    """Convert a string to a slug for anchor links."""
    slug = re.sub(r'[^\w\s-]', '', name.lower())
    slug = re.sub(r'[\s]+', '-', slug)
    return slug


def load_fields_yaml():
    """Load and parse the fields.yaml structure."""
    with open(FIELDS_PATH, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    return data.get('categories', [])


def get_category_for_field(field_name, categories):
    """Determine which category a field belongs to."""
    for cat in categories:
        cat_name = cat.get('name', '')
        for field_def in cat.get('fields', []):
            if field_def.get('name') == field_name:
                return cat_name
    return None


def format_value(value, max_line_length=100):
    """Format a value for display in markdown, handling complex types."""
    if value is None or value == '':
        return ''
    
    # If contains [uncertain], skip (should already be filtered)
    if '[uncertain]' in str(value):
        return '[uncertain]'
    
    # List of dicts
    if isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
        lines = []
        for item in value[:5]:  # Show max 5 items
            kv_pairs = []
            for k, v in item.items():
                v_str = str(v)[:50] if v else ''
                kv_pairs.append(f"{k}: {v_str}")
            lines.append(" | ".join(kv_pairs))
        if len(value) > 5:
            lines.append(f"+ {len(value) - 5} more")
        return "<br>".join(lines)
    
    # Normal list
    if isinstance(value, list):
        if len(value) == 0:
            return ''
        if len(value) <= 3:
            return ", ".join(str(v) for v in value)
        else:
            result = ", ".join(str(v) for v in value[:3])
            result += f" + {len(value) - 3} more"
            return result
    
    # Nested dict - recursive formatting
    if isinstance(value, dict):
        lines = []
        for k, v in value.items():
            formatted_v = format_value(v, max_line_length)
            if formatted_v:
                lines.append(f"{k}: {formatted_v}")
        if lines:
            return "; ".join(lines)
        return str(value)
    
    # String formatting
    s = str(value)
    if len(s) > max_line_length:
        # Add line breaks every max_line_length chars
        chunks = [s[i:i+max_line_length] for i in range(0, len(s), max_line_length)]
        return "<br>".join(chunks)
    return s


def extract_from_json(json_data, field_name, categories):
    """Extract a field value from JSON, supporting flat and nested structures."""
    # Field lookup order: Top level -> category mapping key -> Traverse all nested dicts
    
    # 1. Check top level
    if field_name in json_data:
        return json_data[field_name]
    
    # 2. Check category mapping keys
    for cat_key, cat_names in CATEGORY_MAPPING.items():
        if field_name in cat_names:
            # Try to find in nested structure under this category
            pass
    
    # 3. Traverse all nested dicts recursively
    def traverse_dict(d):
        if not isinstance(d, dict):
            return None
        if field_name in d:
            return d[field_name]
        for k, v in d.items():
            result = traverse_dict(v)
            if result is not None:
                return result
        return None
    
    result = traverse_dict(json_data)
    if result is not None:
        return result
    
    return None


def process_json_file(json_path, categories):
    """Process a single JSON file and extract relevant data."""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    item_name = os.path.splitext(os.path.basename(json_path))[0]
    # Convert sluggish name back for display
    display_name = item_name.replace('_', ' ')
    
    result = {
        'name': display_name,
        'slug': item_name,
        'categories': {},
    }
    
    # Extract fields by category
    for cat in categories:
        cat_name = cat.get('name', '')
        cat_fields = {}
        
        # Get the mapping for this category
        mapped_keys = CATEGORY_MAPPING.get(cat_name, [cat_name])
        
        for field_def in cat.get('fields', []):
            field_name = field_def.get('name', '')
            
            # Skip internal/uncertain fields
            if field_name in INTERNAL_FIELDS:
                continue
            
            # Check if field name is in uncertain list
            if field_name in data.get('uncertain', []):
                cat_fields[field_name] = '[uncertain]'
                continue
            
            # Extract value from JSON
            value = extract_from_json(data, field_name, categories)
            
            # Skip if value contains [uncertain] or is None/empty
            if value is None:
                continue
            if isinstance(value, str) and '[uncertain]' in value:
                cat_fields[field_name] = '[uncertain]'
                continue
            
            # Format the value
            if value:  # Non-empty
                cat_fields[field_name] = format_value(value)
            
            # If field not found but exists in JSON (extra field)
            if field_name not in data and field_name not in uncertain_fields:
                # Check if it's an extra field not in fields.yaml
                pass
        
        result['categories'][cat_name] = cat_fields
    
    # Collect extra fields (in JSON but not in fields.yaml)
    uncertain_fields = data.get('uncertain', [])
    extra_fields = {}
    for key in data:
        if key not in INTERNAL_FIELDS and key not in uncertain_fields:
            # Check if this field is already captured
            found = False
            for cat in categories:
                for field_def in cat.get('fields', []):
                    if field_def.get('name') == key:
                        found = True
                        break
                if found:
                    break
            if not found:
                extra_fields[key] = format_value(data[key])
    
    if extra_fields:
        result['categories']['Other Info'] = extra_fields
    
    return result


def generate_toc(items, toc_summary_fields):
    """Generate the Table of Contents section."""
    toc_lines = []
    toc_lines.append("# Central Asian Bronze Age Rock Art Publications")
    toc_lines.append("")
    toc_lines.append("## Table of Contents")
    toc_lines.append("")
    
    for i, item in enumerate(items, 1):
        # Create anchor link from name
        anchor = slugify(item['name'])
        toc_entry = f"{i}. [{item['name']}](#{anchor})"
        
        # Add summary fields
        summary_parts = []
        for field in toc_summary_fields:
            val = item['categories'].get('Basic Info', {}).get(field, '')
            if val:
                summary_parts.append(f"{field.capitalize()}: {val}")
        
        if summary_parts:
            toc_entry += " - " + " | ".join(summary_parts)
        
        toc_lines.append(toc_entry)
    
    toc_lines.append("")
    return "\n".join(toc_lines)


def generate_detailed_report(items, categories):
    """Generate the detailed content section."""
    detailed_sections = []
    detailed_sections.append("## Detailed Content")
    detailed_sections.append("")
    
    for i, item in enumerate(items, 1):
        name = item['name']
        anchor = slugify(name)
        
        detailed_sections.append(f"### {i}. {name} <a id={anchor}></a>")
        detailed_sections.append("")
        
        # Basic Info
        basic = item['categories'].get('Basic Info', {})
        if basic:
            detailed_sections.append("<u>Basic Info</u>")
            for k, v in basic.items():
                if v:
                    detailed_sections.append(f"- **{k}**: {v}")
            detailed_sections.append("")
        
        # Other categories
        for cat_name in ['Geographic & Site Context', 'Chronology', 'Rock Art Corpus', 
                         'Spatial Analysis', 'Pattern & Iconographic Analysis',
                         'Methodology & Data', 'Theoretical Framework', 'Significance & Gaps']:
            cat_data = item['categories'].get(cat_name, {})
            if cat_data:
                detailed_sections.append(f"<u>{cat_name}</u>")
                for k, v in cat_data.items():
                    if v:
                        detailed_sections.append(f"- **{k}**: {v}")
                detailed_sections.append("")
        
        # Other Info
        other_info = item['categories'].get('Other Info', {})
        if other_info:
            detailed_sections.append("<u>Other Info</u>")
            for k, v in other_info.items():
                if v:
                    detailed_sections.append(f"- **{k}**: {v}")
            detailed_sections.append("")
    
    detailed_sections.append("")
    return "\n".join(detailed_sections)


def main():
    """Main function to generate the report."""
    
    # Load fields.yaml structure
    categories = load_fields_yaml()
    
    # Find all JSON files in results directory
    json_files = []
    if os.path.isdir(OUTPUT_DIR):
        for fname in os.listdir(OUTPUT_DIR):
            if fname.endswith('.json'):
                json_files.append(os.path.join(OUTPUT_DIR, fname))
    
    # Process each JSON file
    items = []
    for json_path in sorted(json_files):
        item = process_json_file(json_path, categories)
        items.append(item)
    
    # Generate TOC
    toc = generate_toc(items, TOC_SUMMARY_FIELDS)
    
    # Generate detailed content
    detailed = generate_detailed_report(items, categories)
    
    # Combine into full report
    report_content = toc + detailed
    
    # Save report
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    print(f"Report generated: {REPORT_PATH}")
    print(f"Items processed: {len(items)}")
    
    # Also write a summary of what was captured
    print("\nSummary:")
    for item in items:
        basic = item['categories'].get('Basic Info', {})
        year = basic.get('year', 'N/A')
        total_figures = basic.get('total_figures', 'N/A')
        print(f"  - {item['name']}: {year}, {total_figures} figures")


if __name__ == "__main__":
    main()