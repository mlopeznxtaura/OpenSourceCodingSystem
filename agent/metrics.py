"""
NextAura Hybrid Code Generator - Metrics Module
Collects and reports performance metrics for the code generation pipeline.
"""

import time
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from collections import defaultdict
import json

from .logger import setup_logger

logger = setup_logger(__name__)


class MetricsCollector:
    """Collects and aggregates metrics for the code generation pipeline."""
    
    def __init__(self):
        self.request_times: List[float] = []
        self.task_metrics: Dict[str, Dict[str, Any]] = {}
        self.component_metrics: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {'calls': 0, 'errors': 0, 'total_time': 0.0}
        )
        self.validation_stats: Dict[str, int] = defaultdict(int)
        self.start_time: float = time.time()
    
    def start_task(self, task_id: str) -> float:
        """Record the start of a task."""
        start = time.time()
        self.task_metrics[task_id] = {
            'start_time': start,
            'end_time': None,
            'duration': None,
            'status': 'running',
            'stages': []
        }
        return start
    
    def end_task(self, task_id: str, status: str = 'completed'):
        """Record the end of a task."""
        if task_id in self.task_metrics:
            end = time.time()
            start = self.task_metrics[task_id]['start_time']
            self.task_metrics[task_id].update({
                'end_time': end,
                'duration': end - start,
                'status': status
            })
            self.request_times.append(end - start)
        else:
            logger.warning(f"Task {task_id} not found in metrics")
    
    def record_stage(self, task_id: str, stage: str, duration: float, success: bool = True):
        """Record a stage within a task."""
        if task_id in self.task_metrics:
            self.task_metrics[task_id]['stages'].append({
                'stage': stage,
                'duration': duration,
                'success': success,
                'timestamp': time.time()
            })
    
    def record_component_call(self, component: str, duration: float, success: bool = True):
        """Record a call to a component."""
        self.component_metrics[component]['calls'] += 1
        self.component_metrics[component]['total_time'] += duration
        if not success:
            self.component_metrics[component]['errors'] += 1
    
    def record_validation(self, rule_id: int, passed: bool):
        """Record a validation check result."""
        key = f"rule_{rule_id}"
        self.validation_stats[key] += 1
        if passed:
            self.validation_stats[f"{key}_passed"] += 1
        else:
            self.validation_stats[f"{key}_failed"] += 1
    
    def get_average_request_time(self) -> float:
        """Get average request processing time."""
        if not self.request_times:
            return 0.0
        return sum(self.request_times) / len(self.request_times)
    
    def get_throughput(self) -> float:
        """Get requests per second."""
        elapsed = time.time() - self.start_time
        if elapsed == 0:
            return 0.0
        return len(self.request_times) / elapsed
    
    def get_component_stats(self, component: str) -> Dict[str, Any]:
        """Get statistics for a specific component."""
        if component not in self.component_metrics:
            return {'calls': 0, 'errors': 0, 'avg_time': 0.0}
        
        metrics = self.component_metrics[component]
        avg_time = (
            metrics['total_time'] / metrics['calls'] 
            if metrics['calls'] > 0 else 0.0
        )
        
        return {
            'calls': metrics['calls'],
            'errors': metrics['errors'],
            'total_time': metrics['total_time'],
            'avg_time': avg_time,
            'error_rate': metrics['errors'] / metrics['calls'] if metrics['calls'] > 0 else 0.0
        }
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all metrics."""
        completed_tasks = [
            t for t in self.task_metrics.values() 
            if t['status'] != 'running'
        ]
        
        return {
            'uptime_seconds': time.time() - self.start_time,
            'total_requests': len(self.request_times),
            'average_request_time': self.get_average_request_time(),
            'throughput_rps': self.get_throughput(),
            'completed_tasks': len(completed_tasks),
            'running_tasks': len([t for t in self.task_metrics.values() if t['status'] == 'running']),
            'failed_tasks': len([t for t in self.task_metrics.values() if t['status'] == 'failed']),
            'validation_stats': dict(self.validation_stats),
            'component_stats': {
                comp: self.get_component_stats(comp) 
                for comp in self.component_metrics.keys()
            }
        }
    
    def export_to_json(self) -> str:
        """Export metrics to JSON format."""
        return json.dumps(self.get_summary(), indent=2, default=str)
    
    def reset(self):
        """Reset all metrics."""
        self.request_times.clear()
        self.task_metrics.clear()
        self.component_metrics.clear()
        self.validation_stats.clear()
        self.start_time = time.time()


# Global metrics collector instance
global_metrics = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Get the global metrics collector instance."""
    return global_metrics


def timed_component(component_name: str):
    """Decorator to automatically time component calls."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            metrics = get_metrics_collector()
            start = time.time()
            success = True
            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                duration = time.time() - start
                metrics.record_component_call(component_name, duration, success)
        return wrapper
    return decorator
