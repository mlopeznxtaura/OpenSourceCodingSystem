"""
NextAura Hybrid Code Generator - Orchestrator Module
Coordinates all agents and manages the code generation pipeline.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from .config import Config
from .task_queue import TaskQueue
from .state_manager import StateManager
from .llm_coder import LLMCoder
from .template_coder import TemplateCoder
from .hybrid_router import HybridRouter
from .file_writer import FileWriter
from .syntax_check import SyntaxChecker
from .logger import setup_logger

logger = setup_logger(__name__)


class Orchestrator:
    """Main orchestrator for the hybrid code generation pipeline."""
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.task_queue = TaskQueue(self.config)
        self.state_manager = StateManager(self.config)
        self.llm_coder = LLMCoder(self.config)
        self.template_coder = TemplateCoder(self.config)
        self.hybrid_router = HybridRouter(self.config)
        self.file_writer = FileWriter(self.config)
        self.syntax_checker = SyntaxChecker(self.config)
        self._running = False
        
    async def initialize(self) -> bool:
        """Initialize all components."""
        try:
            logger.info("Initializing orchestrator...")
            await self.task_queue.initialize()
            await self.state_manager.initialize()
            await self.llm_coder.initialize()
            await self.template_coder.initialize()
            self._running = True
            logger.info("Orchestrator initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize orchestrator: {e}")
            return False
    
    async def process_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Process a code generation request through the pipeline."""
        task_id = request.get('task_id', f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        try:
            logger.info(f"Processing request {task_id}")
            
            # Update state
            await self.state_manager.update_state(task_id, 'queued', request)
            
            # Route to appropriate coder
            route_decision = await self.hybrid_router.route(request)
            coder_type = route_decision['coder_type']
            
            if coder_type == 'llm':
                result = await self.llm_coder.generate(request)
            elif coder_type == 'template':
                result = await self.template_coder.generate(request)
            else:
                raise ValueError(f"Unknown coder type: {coder_type}")
            
            # Validate syntax
            syntax_valid = await self.syntax_checker.check(result['code'], result['language'])
            if not syntax_valid:
                raise ValueError("Generated code failed syntax validation")
            
            # Write output
            output_path = await self.file_writer.write(result, task_id)
            
            # Update state
            await self.state_manager.update_state(
                task_id, 
                'completed', 
                {'output_path': str(output_path), **result}
            )
            
            logger.info(f"Request {task_id} completed successfully")
            return {
                'status': 'success',
                'task_id': task_id,
                'output_path': str(output_path),
                **result
            }
            
        except Exception as e:
            logger.error(f"Request {task_id} failed: {e}")
            await self.state_manager.update_state(task_id, 'failed', {'error': str(e)})
            return {
                'status': 'failed',
                'task_id': task_id,
                'error': str(e)
            }
    
    async def shutdown(self):
        """Gracefully shutdown all components."""
        logger.info("Shutting down orchestrator...")
        self._running = False
        await self.task_queue.shutdown()
        await self.state_manager.shutdown()
        await self.llm_coder.shutdown()
        await self.template_coder.shutdown()
        logger.info("Orchestrator shutdown complete")
    
    async def health_check(self) -> Dict[str, Any]:
        """Return health status of all components."""
        return {
            'status': 'healthy' if self._running else 'not_running',
            'components': {
                'task_queue': await self.task_queue.health_check(),
                'state_manager': await self.state_manager.health_check(),
                'llm_coder': await self.llm_coder.health_check(),
                'template_coder': await self.template_coder.health_check(),
                'hybrid_router': await self.hybrid_router.health_check(),
            }
        }


async def main():
    """Main entry point for standalone execution."""
    orchestrator = Orchestrator()
    await orchestrator.initialize()
    
    # Example request
    request = {
        'prompt': 'Create a Python function to calculate fibonacci',
        'language': 'python',
        'framework': None
    }
    
    result = await orchestrator.process_request(request)
    print(f"Result: {result}")
    
    await orchestrator.shutdown()


if __name__ == '__main__':
    asyncio.run(main())
