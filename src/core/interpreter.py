"""
LLM-based instruction interpreter using Google Gemini API.
"""
import json
import os
from typing import Dict, Any
from google import genai
from google.genai import types
from loguru import logger

from .base import InstructionInterpreter, ActionType, EmailInstruction


class GeminiInstructionInterpreter(InstructionInterpreter):
    """Gemini-powered instruction interpreter"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Configure Gemini
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = 'models/gemini-1.5-flash'
        
    async def parse_instruction(self, instruction: str, action_type: ActionType) -> Dict[str, Any]:
        """Parse natural language instruction into structured data"""
        
        if action_type == ActionType.SEND_EMAIL:
            return await self._parse_email_instruction(instruction)
        else:
            raise NotImplementedError(f"Action type {action_type} not yet supported")
    
    async def _parse_email_instruction(self, instruction: str) -> Dict[str, Any]:
        """Parse email-specific instruction"""
        
        system_prompt = """You are an AI assistant that extracts email information from natural language instructions.
        
Given a natural language instruction about sending an email, extract the following information and return it as valid JSON:
- recipient: The email address or name to send to (required)
- subject: The email subject line (required) 
- body: The email message content (required)
- cc: List of CC recipients (optional, can be empty list)
- bcc: List of BCC recipients (optional, can be empty list)
- attachments: List of file paths to attach (optional, can be empty list)

Rules:
1. If recipient is just a name (like "Alice"), keep it as is - the system will handle email resolution
2. Infer reasonable subject and body if not explicitly provided
3. Extract any mentioned file paths for attachments
4. Return only valid JSON, no additional text

Examples:

Input: "Send an email to alice@example.com with subject 'Meeting Update' saying 'The meeting is moved to 3pm'"
Output: {"recipient": "alice@example.com", "subject": "Meeting Update", "body": "The meeting is moved to 3pm", "cc": [], "bcc": [], "attachments": []}

Input: "Email Bob about the project deadline being tomorrow"
Output: {"recipient": "Bob", "subject": "Project Deadline Update", "body": "Hi Bob, I wanted to let you know that the project deadline is tomorrow.", "cc": [], "bcc": [], "attachments": []}

Now extract from this instruction:"""

        try:
            # Use Gemini to parse the instruction
            prompt = f"{system_prompt}\n\nInput: \"{instruction}\""
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=1000,
                )
            )
            
            # Parse the JSON response
            response_text = response.text.strip()
            logger.info(f"Gemini response: {response_text}")
            
            # Clean up response if it has markdown formatting
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            
            email_data = json.loads(response_text)
            
            # Validate the parsed data
            email_instruction = EmailInstruction(**email_data)
            
            return email_instruction.dict()
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini JSON response: {e}")
            logger.error(f"Raw response: {response_text}")
            raise ValueError(f"Invalid JSON response from Gemini: {e}")
        except Exception as e:
            logger.error(f"Error parsing instruction with Gemini: {e}")
            raise
    
    async def generate_ui_steps(self, provider_name: str, email_data: Dict[str, Any], dom_context: str = "") -> Dict[str, Any]:
        """Generate UI-specific steps for a provider using Gemini"""
        
        system_prompt = f"""You are an AI assistant that generates step-by-step UI automation instructions for web email providers.

Given email data and information about a web email interface ({provider_name}), generate a list of UI interaction steps.

Email Data: {json.dumps(email_data, indent=2)}

Generate steps as a JSON object with this structure:
{{
    "steps": [
        {{
            "action": "click|fill|wait|navigate",
            "selector": "CSS selector or description",
            "value": "value to input (for fill actions)",
            "description": "Human readable description",
            "timeout": 5000
        }}
    ]
}}

For {provider_name}, consider the typical UI flow:
1. Navigate to compose page/button
2. Fill recipient field
3. Fill subject field  
4. Fill message body
5. Send the email

Make the selectors generic but logical for {provider_name}. Focus on common element patterns.
Return only valid JSON."""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=system_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=1500,
                )
            )
            
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            
            ui_steps = json.loads(response_text)
            logger.info(f"Generated {len(ui_steps.get('steps', []))} UI steps for {provider_name}")
            
            return ui_steps
            
        except Exception as e:
            logger.error(f"Error generating UI steps: {e}")
            raise
