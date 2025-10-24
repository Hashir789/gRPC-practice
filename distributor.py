"""
Task Distributor Service with Priority Queue
Implements a gRPC service that manages task distribution to agents based on priority.
"""
import time
import heapq
import threading
from typing import Dict, List, Optional
import grpc
from concurrent import futures

import task_service_pb2
import task_service_pb2_grpc


class PriorityTask:
    """Wrapper for tasks with priority calculation."""
    
    def __init__(self, task: task_service_pb2.Task):
        self.task = task
        self.priority_score = self._calculate_priority()
    
    def _calculate_priority(self) -> int:
        """Calculate priority based on user tier, processing time, and wait time."""
        # Base priority (higher is better)
        base_priority = 0
        
        # User tier priority (paid users get higher priority)
        if self.task.user_tier == task_service_pb2.PAID:
            base_priority += 1000
        else:  # FREE
            base_priority += 100
        
        # Processing time priority (shorter tasks get higher priority)
        # Invert processing time so shorter tasks have higher priority
        processing_priority = max(0, 1000 - self.task.processing_time)
        base_priority += processing_priority
        
        # Wait time priority (older tasks get higher priority)
        current_time = int(time.time())
        wait_time = current_time - self.task.created_at
        wait_priority = min(wait_time * 10, 500)  # Cap at 500 to prevent overflow
        base_priority += wait_priority
        
        return base_priority
    
    def __lt__(self, other):
        """For heapq (min-heap), we want higher priority first, so invert comparison."""
        return self.priority_score > other.priority_score
    
    def __eq__(self, other):
        return self.priority_score == other.priority_score


class TaskDistributorService(task_service_pb2_grpc.TaskDistributorServicer):
    """Task Distributor Service implementation."""
    
    def __init__(self):
        self.task_queue = []  # Priority queue using heapq
        self.assigned_tasks = {}  # task_id -> agent_id mapping
        self.available_agents = set()  # Set of available agent IDs
        self.lock = threading.Lock()
    
    def AddTask(self, request, context):
        """Add a new task to the priority queue."""
        try:
            with self.lock:
                # Set creation time if not already set
                if request.task.created_at == 0:
                    request.task.created_at = int(time.time())
                
                # Create priority task wrapper
                priority_task = PriorityTask(request.task)
                
                # Add to priority queue
                heapq.heappush(self.task_queue, priority_task)
                
                print(f"Added task {request.task.id} with priority {priority_task.priority_score}")
                
                return task_service_pb2.AddTaskResponse(
                    success=True,
                    message=f"Task {request.task.id} added to queue"
                )
        except Exception as e:
            return task_service_pb2.AddTaskResponse(
                success=False,
                message=f"Error adding task: {str(e)}"
            )
    
    def AssignTask(self, request, context):
        """Assign the highest priority task to an agent."""
        try:
            with self.lock:
                # Check if there are tasks in queue
                if not self.task_queue:
                    return task_service_pb2.AssignTaskResponse(
                        success=False,
                        message="No tasks available in queue"
                    )
                
                # Get highest priority task
                priority_task = heapq.heappop(self.task_queue)
                task = priority_task.task
                
                # Mark task as assigned
                self.assigned_tasks[task.id] = request.agent_id
                
                print(f"Assigned task {task.id} to agent {request.agent_id}")
                
                return task_service_pb2.AssignTaskResponse(
                    success=True,
                    task=task,
                    message=f"Task {task.id} assigned to agent {request.agent_id}"
                )
        except Exception as e:
            return task_service_pb2.AssignTaskResponse(
                success=False,
                message=f"Error assigning task: {str(e)}"
            )
    
    def CompleteTask(self, request, context):
        """Mark a task as completed by an agent."""
        try:
            with self.lock:
                task_id = request.task_id
                
                # Check if task was assigned to this agent
                if task_id not in self.assigned_tasks:
                    return task_service_pb2.CompleteTaskResponse(
                        success=False,
                        message=f"Task {task_id} not found in assigned tasks"
                    )
                
                if self.assigned_tasks[task_id] != request.agent_id:
                    return task_service_pb2.CompleteTaskResponse(
                        success=False,
                        message=f"Task {task_id} not assigned to agent {request.agent_id}"
                    )
                
                # Remove from assigned tasks
                del self.assigned_tasks[task_id]
                
                status = "completed successfully" if request.success else "failed"
                print(f"Task {task_id} {status} by agent {request.agent_id}")
                
                return task_service_pb2.CompleteTaskResponse(
                    success=True,
                    message=f"Task {task_id} {status}"
                )
        except Exception as e:
            return task_service_pb2.CompleteTaskResponse(
                success=False,
                message=f"Error completing task: {str(e)}"
            )
    
    def GetQueueStatus(self, request, context):
        """Get current queue status and pending tasks."""
        try:
            with self.lock:
                # Convert priority queue to list for response
                pending_tasks = []
                temp_queue = []
                
                # Extract all tasks from heap
                while self.task_queue:
                    priority_task = heapq.heappop(self.task_queue)
                    pending_tasks.append(priority_task.task)
                    temp_queue.append(priority_task)
                
                # Restore the heap
                for priority_task in temp_queue:
                    heapq.heappush(self.task_queue, priority_task)
                
                return task_service_pb2.GetQueueStatusResponse(
                    queue_size=len(self.task_queue),
                    pending_tasks=pending_tasks
                )
        except Exception as e:
            return task_service_pb2.GetQueueStatusResponse(
                queue_size=0,
                pending_tasks=[]
            )


def serve():
    """Start the distributor server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    task_service_pb2_grpc.add_TaskDistributorServicer_to_server(
        TaskDistributorService(), server
    )
    
    # Try different ports if 50051 is not available
    ports_to_try = [50051, 50052, 50053, 50054, 50055]
    listen_addr = None
    
    for port in ports_to_try:
        try:
            listen_addr = f'localhost:{port}'
            server.add_insecure_port(listen_addr)
            print(f"Starting Task Distributor server on {listen_addr}")
            break
        except Exception as e:
            print(f"Port {port} not available, trying next...")
            continue
    
    if listen_addr is None:
        print("Error: Could not bind to any available port")
        return
    
    server.start()
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Shutting down server...")
        server.stop(0)


if __name__ == '__main__':
    serve()
