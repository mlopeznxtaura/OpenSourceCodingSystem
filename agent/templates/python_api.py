"""
Template: Python FastAPI Endpoint
Generates a secure FastAPI endpoint with validation and error handling.
"""

TEMPLATE = '''
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, validator
from typing import Optional, Any
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

class {input_model}(BaseModel):
    {fields}
    
    @validator('{validated_field}')
    def validate_{validated_field}(cls, v):
        if not v or len(v) < {min_length}:
            raise ValueError("{validation_error}")
        # Prevent injection attacks
        dangerous_chars = ['<', '>', ';', '|', '&', '$', '`']
        if any(char in str(v) for char in dangerous_chars):
            raise ValueError("Invalid characters detected")
        return v

class {output_model}(BaseModel):
    status: str
    data: Optional[Any] = None
    message: str

@router.post("/{endpoint}", response_model={output_model})
async def {function_name}(payload: {input_model}):
    """{docstring}"""
    try:
        # Input already validated by Pydantic
        logger.info(f"Processing request for {{payload}}")
        
        # Business logic
        {logic}
        
        return {output_model}(
            status="success",
            data={return_data},
            message="Operation completed successfully"
        )
    
    except ValueError as e:
        logger.warning(f"Validation error: {{e}}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        logger.error(f"Unexpected error: {{e}}", exc_info=False)
        raise HTTPException(
            status_code=500, 
            detail="An unexpected error occurred"
        )
'''

METADATA = {
    'language': 'python',
    'type': 'api_endpoint',
    'framework': 'fastapi',
    'complexity': 'intermediate',
    'validation_rules': [1, 2, 3, 4, 7, 10]
}
