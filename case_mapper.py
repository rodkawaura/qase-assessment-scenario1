"""
Case Mapping Builder
Handles building mappings between test cases using custom fields
"""


def build_case_mapping(cases, link_field_id):
    """
    Build mapping from custom field values to case IDs.
    
    Args:
        cases: List of test cases from Qase API
        link_field_id: Custom field ID to use for mapping
    
    Returns:
        Tuple of (mapping dict, list of missing case IDs)
        mapping: {field_value: case_id}
        missing: list of case IDs without the custom field
    """
    mapping = {}
    missing = []

    for case in cases:
        case_id = case["id"]
        custom_fields = case.get("custom_fields", [])

        # custom_fields is a list of {id, value} objects
        linked_value = None
        for field in custom_fields:
            if field.get("id") == link_field_id:
                linked_value = field.get("value")
                break
        
        if linked_value:
            mapping[str(linked_value)] = case_id
        else:
            missing.append(case_id)

    return mapping, missing
