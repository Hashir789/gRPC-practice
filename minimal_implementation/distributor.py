"""
Minimal Task Distributor Service
Simple priority queue with basic PAID vs FREE user tier priority.
"""
import heapq
import threading
import grpc
from concurrent import futures

import task_service_pb2
import task_service_pb2_grpc


class SimpleTask:
    """Minimal task wrapper with simple priority."""
    
    def __init__(self, task):
        self.task = task
        # Simple priority: PAID = 1, FREE = 0
        self.priority = 1 if task.user_tier == task_service_pb2.PAID else 0
    
    def __lt__(self, other):
        """For heapq - higher priority first."""
        return self.priority > other.priority


class MinimalDistributor(task_service_pb2_grpc.TaskDistributorServicer):
    """Minimal task distributor implementation."""
    
    def __init__(self):
        self.task_queue = []
        self.assigned_tasks = {}
        self.lock = threading.Lock()
    
    def AddTask(self, request, context):
        """Add task to queue."""
        try:
            with self.lock:
                simple_task = SimpleTask(request.task)
                heapq.heappush(self.task_queue, simple_task)
                return task_service_pb2.AddTaskResponse(
                    success=True,
                    message=f"Task {request.task.id} added"
                )
        except Exception as e:
            return task_service_pb2.AddTaskResponse(
                success=False,
                message=f"Error: {str(e)}"
            )
    
    def AssignTask(self, request, context):
        """Assign highest priority task."""
        try:
            with self.lock:
                if not self.task_queue:
                    return task_service_pb2.AssignTaskResponse(
                        success=False,
                        message="No tasks available"
                    )
                
                simple_task = heapq.heappop(self.task_queue)
                self.assigned_tasks[simple_task.task.id] = request.agent_id
                
                return task_service_pb2.AssignTaskResponse(
                    success=True,
                    task=simple_task.task,
                    message=f"Task {simple_task.task.id} assigned"
                )
        except Exception as e:
            return task_service_pb2.AssignTaskResponse(
                success=False,
                message=f"Error: {str(e)}"
            )
    
    def CompleteTask(self, request, context):
        """Mark task as completed."""
        try:
            with self.lock:
                if request.task_id in self.assigned_tasks:
                    del self.assigned_tasks[request.task_id]
                    return task_service_pb2.CompleteTaskResponse(
                        success=True,
                        message=f"Task {request.task_id} completed"
                    )
                else:
                    return task_service_pb2.CompleteTaskResponse(
                        success=False,
                        message="Task not found"
                    )
        except Exception as e:
            return task_service_pb2.CompleteTaskResponse(
                success=False,
                message=f"Error: {str(e)}"
            )
    
    def GetQueueStatus(self, request, context):
        """Get queue status."""
        try:
            with self.lock:
                tasks = [simple_task.task for simple_task in self.task_queue]
                return task_service_pb2.GetQueueStatusResponse(
                    queue_size=len(self.task_queue),
                    pending_tasks=tasks
                )
        except Exception as e:
            return task_service_pb2.GetQueueStatusResponse(
                queue_size=0,
                pending_tasks=[]
            )


def serve():
    """Start the minimal distributor server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    task_service_pb2_grpc.add_TaskDistributorServicer_to_server(
        MinimalDistributor(), server
    )
    
    listen_addr = 'localhost:50051'
    server.add_insecure_port(listen_addr)
    print(f"Minimal Distributor running on {listen_addr}")
    
    server.start()
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Shutting down...")
        server.stop(0)


if __name__ == '__main__':
    serve()
