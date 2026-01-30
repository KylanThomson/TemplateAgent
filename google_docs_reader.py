"""
Google Docs Reader
This script retrieves content from a Google Doc and prints it to the terminal.
It uses the Google Docs API with OAuth 2.0 authentication.
"""

import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/documents',  # Read and write Google Docs
    'https://www.googleapis.com/auth/drive'  # Full Drive access to read and copy files
]


def authenticate():
    """
    Authenticate with Google and return credentials.
    
    Returns:
        Credentials object for Google API
    """
    creds = None
    
    # The file token.json stores the user's access and refresh tokens
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired credentials...")
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("ERROR: credentials.json file not found!")
                print("Please follow the setup instructions in GOOGLE_DOCS_SETUP.md")
                return None
            
            print("Starting OAuth flow...")
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
        print("✓ Credentials saved to token.json")
    
    return creds


def get_document_id_from_url(url):
    """
    Extract document ID from a Google Docs URL.
    
    Args:
        url: Full Google Docs URL
        
    Returns:
        Document ID string
    """
    # Google Docs URL format: https://docs.google.com/document/d/{DOCUMENT_ID}/edit
    if '/document/d/' in url:
        doc_id = url.split('/document/d/')[1].split('/')[0]
        return doc_id
    return url  # Assume it's already a document ID


def read_paragraph_element(element):
    """
    Extract text from a paragraph element.
    
    Args:
        element: A ParagraphElement from Google Docs
        
    Returns:
        Text content as string
    """
    text_run = element.get('textRun')
    if not text_run:
        return ''
    return text_run.get('content', '')


def read_structural_elements(elements):
    """
    Recursively read structural elements and extract text.
    
    Args:
        elements: List of structural elements from Google Docs
        
    Returns:
        Complete text content as string
    """
    text = ''
    for value in elements:
        if 'paragraph' in value:
            elements = value.get('paragraph').get('elements')
            for elem in elements:
                text += read_paragraph_element(elem)
        elif 'table' in value:
            # Handle tables
            table = value.get('table')
            for row in table.get('tableRows'):
                cells = row.get('tableCells')
                for cell in cells:
                    text += read_structural_elements(cell.get('content'))
        elif 'tableOfContents' in value:
            # Handle table of contents
            toc = value.get('tableOfContents')
            text += read_structural_elements(toc.get('content'))
    
    return text


def get_google_doc_text(document_id, creds):
    """
    Retrieve and parse text from a Google Doc.
    
    Args:
        document_id: The Google Doc ID
        creds: Google API credentials
        
    Returns:
        Tuple of (document_title, document_text)
    """
    try:
        # Build the Docs API service
        service = build('docs', 'v1', credentials=creds)
        
        # Retrieve the document
        print(f"\nFetching document: {document_id}")
        document = service.documents().get(documentId=document_id).execute()
        
        # Get document title
        doc_title = document.get('title')
        print(f"✓ Document found: {doc_title}")
        
        # Extract text from document body
        doc_content = document.get('body').get('content')
        doc_text = read_structural_elements(doc_content)
        
        return doc_title, doc_text
    
    except HttpError as error:
        print(f'❌ An error occurred: {error}')
        if error.resp.status == 404:
            print("Document not found. Make sure the document ID is correct and you have access to it.")
        elif error.resp.status == 403:
            print("Access denied. Make sure you have permission to view this document.")
        return None, None


def print_document_info(title, text):
    """
    Print document information to terminal in a formatted way.
    
    Args:
        title: Document title
        text: Document text content
    """
    print("\n" + "="*80)
    print(f"DOCUMENT: {title}")
    print("="*80)
    print(text)
    print("="*80)
    print(f"\nTotal characters: {len(text)}")
    print(f"Total lines: {len(text.splitlines())}")
    print(f"Total words: {len(text.split())}")


def save_to_file(title, text, output_dir="google_docs_output"):
    """
    Save document text to a file.
    
    Args:
        title: Document title (used for filename)
        text: Document text content
        output_dir: Directory to save files
        
    Returns:
        Path to saved file
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Sanitize title for filename
    safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
    safe_title = safe_title.replace(' ', '_')
    
    # Save to file
    filepath = os.path.join(output_dir, f"{safe_title}.txt")
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"DOCUMENT: {title}\n")
        f.write("="*80 + "\n\n")
        f.write(text)
    
    print(f"\n✓ Document saved to: {filepath}")
    return filepath


def main():
    """
    Main function to demonstrate Google Docs reading.
    """
    print("="*80)
    print("GOOGLE DOCS READER")
    print("="*80)
    
    # Authenticate
    creds = authenticate()
    if not creds:
        return
    
    print("\n✓ Authentication successful!")
    
    # Get document ID from user
    print("\n" + "-"*80)
    print("Enter the Google Doc URL or Document ID:")
    print("Example URL: https://docs.google.com/document/d/1ABC...xyz/edit")
    print("Example ID: 1ABC...xyz")
    print("-"*80)
    
    doc_input = input("> ").strip()
    
    if not doc_input:
        print("❌ No document ID provided.")
        return
    
    # Extract document ID from URL if needed
    document_id = get_document_id_from_url(doc_input)
    
    # Retrieve document
    title, text = get_google_doc_text(document_id, creds)
    
    if title and text:
        # Print to terminal
        print_document_info(title, text)
        
        # Ask if user wants to save
        save_choice = input("\nSave to file? (y/n): ").strip().lower()
        if save_choice == 'y':
            save_to_file(title, text)
    else:
        print("❌ Failed to retrieve document.")


if __name__ == '__main__':
    main()
