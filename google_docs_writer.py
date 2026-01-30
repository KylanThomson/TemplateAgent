"""
Google Docs Writer
Functions for creating and modifying Google Docs while preserving formatting.
"""

import re
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


def clone_google_doc(source_doc_id, new_title, creds):
    """
    Clone a Google Doc to create a new copy.
    
    Args:
        source_doc_id: ID of the document to clone
        new_title: Title for the new cloned document
        creds: Google API credentials
        
    Returns:
        Tuple of (new_document_id, new_document_url)
    """
    try:
        # Build the Drive API service
        drive_service = build('drive', 'v3', credentials=creds)
        
        # Copy the document
        file_metadata = {
            'name': new_title
        }
        
        print(f"📋 Cloning document...")
        copied_file = drive_service.files().copy(
            fileId=source_doc_id,
            body=file_metadata
        ).execute()
        
        new_doc_id = copied_file.get('id')
        new_doc_url = f"https://docs.google.com/document/d/{new_doc_id}/edit"
        
        print(f"✓ Document cloned successfully!")
        print(f"   New document ID: {new_doc_id}")
        print(f"   URL: {new_doc_url}")
        
        return new_doc_id, new_doc_url
    
    except HttpError as error:
        print(f'❌ Error cloning document: {error}')
        return None, None


def find_and_replace_in_doc(document_id, replacements, creds):
    """
    Find and replace text in a Google Doc while preserving formatting.
    
    Args:
        document_id: The Google Doc ID
        replacements: Dict mapping search text to replacement text
        creds: Google API credentials
        
    Returns:
        Number of replacements made
    """
    try:
        # Build the Docs API service
        docs_service = build('docs', 'v1', credentials=creds)
        
        # Build batch update requests
        requests = []
        
        for search_text, replace_text in replacements.items():
            # Handle list values (arrays)
            if isinstance(replace_text, list):
                replace_text = "\n".join(f"  - {item}" for item in replace_text)
            else:
                replace_text = str(replace_text)
            
            # Create a replaceAllText request
            requests.append({
                'replaceAllText': {
                    'containsText': {
                        'text': search_text,
                        'matchCase': False
                    },
                    'replaceText': replace_text
                }
            })
        
        if not requests:
            print("⚠️  No replacements to make")
            return 0
        
        # Execute batch update
        print(f"🔄 Replacing {len(requests)} variables in document...")
        result = docs_service.documents().batchUpdate(
            documentId=document_id,
            body={'requests': requests}
        ).execute()
        
        # Count total replacements
        total_replacements = sum(
            reply.get('replaceAllText', {}).get('occurrencesChanged', 0)
            for reply in result.get('replies', [])
        )
        
        print(f"✓ Made {total_replacements} replacements")
        return total_replacements
    
    except HttpError as error:
        print(f'❌ Error replacing text: {error}')
        return 0


def create_filled_google_doc_from_template(
    template_doc_id,
    template_title,
    replacements,
    creds,
    new_title_suffix=" - Filled"
):
    """
    Clone a template document and fill it with data while preserving formatting.
    
    Args:
        template_doc_id: ID of the template document
        template_title: Title of the template
        replacements: Dict mapping {{variable: description}} to values
        creds: Google API credentials
        new_title_suffix: Suffix to add to new document title
        
    Returns:
        Tuple of (new_document_id, new_document_url, num_replacements)
    """
    print("\n" + "="*80)
    print("CREATING FILLED GOOGLE DOC")
    print("="*80)
    
    # Step 1: Clone the template
    new_title = template_title + new_title_suffix
    new_doc_id, new_doc_url = clone_google_doc(template_doc_id, new_title, creds)
    
    if not new_doc_id:
        return None, None, 0
    
    # Step 2: Prepare replacements for Google Docs API
    # The API expects exact text to search for
    doc_replacements = {}
    
    for variable_name, value in replacements.items():
        # We need to search for the full {{variable: description}} pattern
        # Since we don't have the descriptions here, we'll search for simpler patterns
        # Pattern: {{variable_name}}
        search_pattern = f"{{{{{variable_name}}}}}"
        doc_replacements[search_pattern] = value
        
        # Also try with any text after colon (common pattern)
        # This is less precise but covers {{variable: description}} patterns
        # We'll use regex-like approach by searching for the start pattern
    
    # Step 3: Replace text in the cloned document
    num_replacements = find_and_replace_in_doc(new_doc_id, doc_replacements, creds)
    
    print("\n" + "="*80)
    print("✅ FILLED GOOGLE DOC CREATED!")
    print("="*80)
    print(f"📄 Document: {new_title}")
    print(f"🔗 URL: {new_doc_url}")
    print(f"✏️  Replacements: {num_replacements}")
    print("="*80)
    
    return new_doc_id, new_doc_url, num_replacements


def replace_template_variables_in_doc(document_id, schema_dict, generated_data, creds):
    """
    Replace template variables ({{var: description}}) with generated values.
    This version searches for the exact {{variable: description}} patterns from parsing.
    
    Args:
        document_id: The Google Doc ID
        schema_dict: Dict mapping variable names to descriptions (from parse_template)
        generated_data: Dict mapping variable names to generated values
        creds: Google API credentials
        
    Returns:
        Number of replacements made
    """
    try:
        docs_service = build('docs', 'v1', credentials=creds)
        
        requests = []
        
        # For each variable, create a replacement request
        for var_name, description in schema_dict.items():
            if var_name in generated_data:
                # Build the exact search pattern: {{var_name: description}}
                search_text = f"{{{{{var_name}: {description}}}}}"
                
                # Get the replacement value
                replace_value = generated_data[var_name]
                
                # Handle list values
                if isinstance(replace_value, list):
                    replace_text = "\n".join(f"  - {item}" for item in replace_value)
                else:
                    replace_text = str(replace_value)
                
                requests.append({
                    'replaceAllText': {
                        'containsText': {
                            'text': search_text,
                            'matchCase': True  # Case sensitive for exact match
                        },
                        'replaceText': replace_text
                    }
                })
        
        if not requests:
            print("⚠️  No variables to replace")
            return 0
        
        # Execute batch update
        print(f"🔄 Replacing {len(requests)} template variables...")
        result = docs_service.documents().batchUpdate(
            documentId=document_id,
            body={'requests': requests}
        ).execute()
        
        # Count total replacements
        total_replacements = sum(
            reply.get('replaceAllText', {}).get('occurrencesChanged', 0)
            for reply in result.get('replies', [])
        )
        
        print(f"✓ Successfully replaced {total_replacements} occurrences")
        
        return total_replacements
    
    except HttpError as error:
        print(f'❌ Error replacing template variables: {error}')
        return 0
