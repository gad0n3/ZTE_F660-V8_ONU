import re
import xml.etree.ElementTree as ET

def parse_zte_xml(xml_str):
    """Parses the pseudo-XML output from ZTE sendcmd into dictionaries."""
    results = []
    try:
        # Match <Tbl ...> </Tbl>
        match = re.search(r'(<Tbl.*?</Tbl>)', xml_str, re.DOTALL)
        if not match:
            return []
        
        clean_xml = match.group(1)
        root = ET.fromstring(clean_xml)
        for row in root.findall('Row'):
            row_data = {"_row_no": row.get("No")}
            for dm in row.findall('DM'):
                name = dm.get('name')
                val = dm.get('val')
                row_data[name] = val
            results.append(row_data)
    except Exception:
        pass
    return results

def extract_nvram_val(output, key):
    """Extracts a specific value from NVRAM show or get output."""
    # Handle 'key=value' format from 'nvram show'
    match = re.search(rf'{key}=(.*)', output)
    if match:
        return match.group(1).strip()
    
    # Fallback to direct value (if output is just the value from 'nvram get')
    lines = [l.strip() for l in output.splitlines() if l.strip()]
    if lines:
        val = lines[0]
        # Ignore shell prompts or error messages
        if val == "/" or val == "#" or "not found" in val.lower():
            return None
        return val
    
    return None
