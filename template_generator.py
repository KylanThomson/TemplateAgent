"""
Template-based Content Generator using Groq API
This script parses text templates with {{variable: description}} syntax,
dynamically creates a schema, and uses Groq's 120B model to generate
structured JSON data that adheres to the template structure.
"""

import json
import re
import os
from typing import Dict, Any, List, Tuple
from pydantic import BaseModel, Field, create_model
from groq import Groq


def parse_template(template_path: str) -> Tuple[str, Dict[str, str]]:
    """
    Parse a template file to extract variables and their descriptions.
    
    Template syntax: {{variable_name: description of the variable}}
    
    Args:
        template_path: Path to the template text file
        
    Returns:
        Tuple of (template_content, schema_dict)
        - template_content: The full template text
        - schema_dict: Dictionary mapping variable names to descriptions
    """
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    # Regex pattern to match {{variable: description}}
    pattern = r'\{\{([^:}]+):\s*([^}]+)\}\}'
    
    # Find all matches
    matches = re.findall(pattern, template_content)
    
    # Create schema dictionary
    schema_dict = {}
    for variable_name, description in matches:
        variable_name = variable_name.strip()
        description = description.strip()
        schema_dict[variable_name] = description
    
    return template_content, schema_dict


def create_json_schema(schema_dict: Dict[str, str]) -> Dict[str, Any]:
    """
    Create a JSON schema from the parsed template variables.
    
    Args:
        schema_dict: Dictionary mapping variable names to descriptions
        
    Returns:
        JSON schema dictionary
    """
    properties = {}
    
    for variable_name, description in schema_dict.items():
        # Determine type based on description keywords
        if 'list' in description.lower() or 'array' in description.lower():
            properties[variable_name] = {
                "type": "array",
                "description": description,
                "items": {"type": "string"}
            }
        elif 'number' in description.lower() or 'amount' in description.lower() or 'rate' in description.lower():
            properties[variable_name] = {
                "type": ["string", "number"],
                "description": description
            }
        else:
            properties[variable_name] = {
                "type": "string",
                "description": description
            }
    
    json_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "properties": properties,
        "required": list(schema_dict.keys())
    }
    
    return json_schema


def create_pydantic_model(schema_dict: Dict[str, str]) -> type[BaseModel]:
    """
    Dynamically create a Pydantic model from the schema dictionary.
    
    Args:
        schema_dict: Dictionary mapping variable names to descriptions
        
    Returns:
        Dynamically created Pydantic model class
    """
    fields = {}
    
    for variable_name, description in schema_dict.items():
        # Determine type based on description keywords
        if 'list' in description.lower() or 'array' in description.lower():
            field_type = List[str]
        else:
            field_type = str
        
        fields[variable_name] = (field_type, Field(..., description=description))
    
    # Create dynamic Pydantic model
    DynamicModel = create_model('DynamicTemplateModel', **fields)
    
    return DynamicModel


def create_prompt_with_schema(template_content: str, json_schema: Dict[str, Any], user_context: str = "") -> str:
    """
    Create a prompt that includes the template and schema for the AI model.
    
    Args:
        template_content: The original template text
        json_schema: The JSON schema
        user_context: Additional context from the user
        
    Returns:
        Combined prompt string
    """
    schema_str = json.dumps(json_schema, indent=2)
    
    prompt = f"""You are a professional content generator. Based on the following template and schema, generate realistic and appropriate data in JSON format.

TEMPLATE:
{template_content}

SCHEMA:
{schema_str}

{f"ADDITIONAL CONTEXT: {user_context}" if user_context else ""}

Generate a complete JSON object with values for all fields in the schema. The values should be realistic, professional, and appropriate for the template context. Ensure the response is valid JSON matching the schema exactly."""
    
    return prompt


def generate_from_template(
    template_path: str,
    api_key: str,
    user_context: str = "",
    save_schema: bool = True
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Generate content from a template using Groq's 120B model.
    
    Args:
        template_path: Path to the template file
        api_key: Groq API key
        user_context: Additional context for generation
        save_schema: Whether to save the generated schema to a file
        
    Returns:
        Tuple of (generated_data, json_schema)
    """
    print(f"\n{'='*80}")
    print(f"Processing template: {template_path}")
    print('='*80)
    
    # Parse the template
    template_content, schema_dict = parse_template(template_path)
    
    print(f"\nFound {len(schema_dict)} variables:")
    for var_name, description in schema_dict.items():
        print(f"  - {var_name}: {description}")
    
    # Create JSON schema
    json_schema = create_json_schema(schema_dict)
    
    # Create Pydantic model for validation
    DynamicModel = create_pydantic_model(schema_dict)
    
    # Create the Groq client
    client = Groq(api_key=api_key)
    
    # Create the prompt
    full_prompt = create_prompt_with_schema(template_content, json_schema, user_context)
    
    # Make the API call
    print("\n⏳ Calling Groq API...")
    completion = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": full_prompt
            }
        ],
        temperature=1,
        max_completion_tokens=8192,
        top_p=1,
        reasoning_effort="medium",
        stream=False,
        response_format={"type": "json_object"},
        stop=None
    )
    
    # Extract the response
    response_content = completion.choices[0].message.content
    
    print("\n" + "="*80)
    print("Raw API Response:")
    print("="*80)
    print(response_content)
    print("="*80 + "\n")
    
    # Parse JSON response
    generated_data = json.loads(response_content)
    
    # Validate with Pydantic
    try:
        validated_model = DynamicModel(**generated_data)
        print("✅ Data validated successfully with Pydantic!")
        return validated_model.model_dump(), json_schema
    except Exception as e:
        print(f"⚠️  Pydantic validation warning: {e}")
        print("Returning data without strict validation")
        return generated_data, json_schema


def fill_template(template_path: str, data: Dict[str, Any]) -> str:
    """
    Fill a template with generated data.
    
    Args:
        template_path: Path to the template file
        data: Dictionary with values for template variables
        
    Returns:
        Filled template string
    """
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    # Replace each {{variable: description}} with the actual value
    for variable_name, value in data.items():
        # Handle list values
        if isinstance(value, list):
            value = "\n".join(f"  - {item}" for item in value)
        
        # Pattern to match {{variable_name: description}}
        pattern = r'\{\{' + re.escape(variable_name) + r':\s*[^}]+\}\}'
        template_content = re.sub(pattern, str(value), template_content)
    
    return template_content


def save_output(data: Dict[str, Any], filled_content: str, json_schema: Dict[str, Any], template_path: str):
    """
    Save generated data and filled template to files in organized folder structure.
    
    Args:
        data: Generated data dictionary
        filled_content: Template filled with data
        json_schema: The JSON schema
        template_path: Original template path (used for naming output files)
    """
    # Get the base name without extension
    base_name = os.path.splitext(os.path.basename(template_path))[0]
    
    # Create outputs directory structure
    outputs_dir = "outputs"
    template_output_dir = os.path.join(outputs_dir, base_name)
    os.makedirs(template_output_dir, exist_ok=True)
    
    # Save schema
    schema_file = os.path.join(template_output_dir, f"{base_name}_schema.json")
    with open(schema_file, 'w', encoding='utf-8') as f:
        json.dump(json_schema, f, indent=2)
    print(f"✓ Schema saved to: {schema_file}")
    
    # Save JSON data as .json
    json_file = os.path.join(template_output_dir, f"{base_name}_output.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    print(f"✓ JSON output saved to: {json_file}")
    
    # Save JSON data as .txt (formatted)
    json_txt_file = os.path.join(template_output_dir, f"{base_name}_output.txt")
    with open(json_txt_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    print(f"✓ JSON output saved to: {json_txt_file}")
    
    # Save filled template
    filled_file = os.path.join(template_output_dir, f"{base_name}_filled.txt")
    with open(filled_file, 'w', encoding='utf-8') as f:
        f.write(filled_content)
    print(f"✓ Filled template saved to: {filled_file}")


def main():
    """
    Main function to process all template files.
    """
    # API Key - Load from environment variable
    API_KEY = os.getenv("GROQ_API_KEY", "your_groq_api_key_here")
    
    if API_KEY == "your_groq_api_key_here":
        print("⚠️  Warning: GROQ_API_KEY environment variable not set!")
        print("Please set it with: export GROQ_API_KEY='your_key_here'")
        return
    
    # List of all templates to process
    templates = [
        ("sow_template.txt", "Generate an SOW for a data migration project with Google Workspace connectors"),
        ("invoice_template.txt", "Generate an invoice for software consulting services totaling $5000"),
        ("meeting_notes_template.txt", "Generate meeting notes for a quarterly business review"),
        ("proposal_template.txt", "Generate a project proposal for a web application development project"),
        ("email_template.txt", "Generate a professional follow-up email after a client meeting"),
        ("contract_template.txt", "Generate a service agreement contract for IT consulting services"),
        ("report_template.txt", "Generate a monthly project status report for a software development project")
    ]
    
    print("\n" + "="*80)
    print("TEMPLATE GENERATOR - Processing All Templates")
    print("="*80)
    
    for i, (template_file, context) in enumerate(templates, 1):
        print(f"\n{'='*80}")
        print(f"TEMPLATE {i}/{len(templates)}: {template_file}")
        print("="*80)
        
        try:
            # Generate from template
            data, schema = generate_from_template(
                template_path=template_file,
                api_key=API_KEY,
                user_context=context,
                save_schema=True
            )
            
            # Fill the template
            filled = fill_template(template_file, data)
            
            print("\n" + "="*80)
            print("Filled Template Preview:")
            print("="*80)
            print(filled[:500] + "..." if len(filled) > 500 else filled)
            print("="*80)
            
            # Save outputs
            save_output(data, filled, schema, template_file)
            
        except FileNotFoundError:
            print(f"⚠️  Template file not found: {template_file}")
            continue
        except Exception as e:
            print(f"❌ Error processing {template_file}: {str(e)}")
            continue
    
    print("\n" + "="*80)
    print("✅ All templates processed successfully!")
    print(f"📁 Outputs saved in the 'outputs/' directory")
    print("="*80)


if __name__ == "__main__":
    main()
