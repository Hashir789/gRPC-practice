"""
Minimal Test Client
Simple client to add tasks and test the system.
"""
import time
import task_service_pb2
import task_service_pb2_grpc
import grpc


class MinimalClient:
    """Minimal test client."""
    
    def __init__(self, distributor_address='localhost:50051'):
        self.channel = grpc.insecure_channel(distributor_address)
        self.stub = task_service_pb2_grpc.TaskDistributorStub(self.channel)
    
    def add_task(self, task_id, description, processing_time, user_tier):
        """Add a task."""
        task = task_service_pb2.Task(
            id=task_id,
            description=description,
            processing_time=processing_time,
            user_tier=user_tier
        )
        
        request = task_service_pb2.AddTaskRequest(task=task)
        response = self.stub.AddTask(request)
        
        print(f"Add task {task_id}: {response.message}")
        return response.success
    
    def get_status(self):
        """Get queue status."""
        request = task_service_pb2.GetQueueStatusRequest()
        response = self.stub.GetQueueStatus(request)
        
        print(f"Queue: {response.queue_size} tasks")
        for task in response.pending_tasks:
            tier = "PAID" if task.user_tier == task_service_pb2.PAID else "FREE"
            print(f"  - {task.id}: {task.description} ({tier}, {task.processing_time}s)")
        
        return response
    
    def close(self):
        """Close connection."""
        self.channel.close()


def main():
    """Test the minimal system."""
    print("Minimal Task Distribution System Test")
    print("=" * 40)
    
    try:
        client = MinimalClient()
        
        # Add test tasks
        print("Adding test tasks...")
        client.add_task("task1", "Process payment", 2, task_service_pb2.PAID)
        client.add_task("task2", "Generate report", 5, task_service_pb2.FREE)
        client.add_task("task3", "Send email", 1, task_service_pb2.PAID)
        client.add_task("task4", "Update profile", 3, task_service_pb2.FREE)
        
        # Check status
        print("\nQueue status:")
        client.get_status()
        
        client.close()
        
    except grpc.RpcError as e:
        print(f"gRPC Error: {e}")
        print("Make sure the distributor is running: python distributor.py")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()
