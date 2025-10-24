"""
Client for testing the task distribution system.
"""
import time
import random
import task_service_pb2
import task_service_pb2_grpc
import grpc


class TaskClient:
    """Client for interacting with the task distributor."""
    
    def __init__(self, distributor_address: str = 'localhost:50051'):
        self.distributor_address = distributor_address
        self.channel = grpc.insecure_channel(distributor_address)
        self.stub = task_service_pb2_grpc.TaskDistributorStub(self.channel)
    
    def add_task(self, task_id: str, description: str, processing_time: int, 
                 user_tier: task_service_pb2.UserTier) -> bool:
        """Add a task to the distributor."""
        task = task_service_pb2.Task(
            id=task_id,
            description=description,
            processing_time=processing_time,
            user_tier=user_tier,
            created_at=int(time.time())
        )
        
        request = task_service_pb2.AddTaskRequest(task=task)
        response = self.stub.AddTask(request)
        
        print(f"Add task {task_id}: {response.message}")
        return response.success
    
    def get_queue_status(self):
        """Get current queue status."""
        request = task_service_pb2.GetQueueStatusRequest()
        response = self.stub.GetQueueStatus(request)
        
        print(f"Queue status: {response.queue_size} tasks pending")
        for task in response.pending_tasks:
            tier = "PAID" if task.user_tier == task_service_pb2.PAID else "FREE"
            print(f"  - Task {task.id}: {task.description} ({tier}, {task.processing_time}s)")
        
        return response
    
    def close(self):
        """Close the client connection."""
        self.channel.close()


def create_sample_tasks():
    """Create sample tasks for testing."""
    client = TaskClient()
    
    # Create various tasks with different priorities
    tasks = [
        # Paid user, short task (high priority)
        ("task_1", "Process payment", 2, task_service_pb2.PAID),
        # Free user, long task (low priority)
        ("task_2", "Generate report", 10, task_service_pb2.FREE),
        # Paid user, medium task (medium-high priority)
        ("task_3", "Send notification", 5, task_service_pb2.PAID),
        # Free user, short task (medium priority)
        ("task_4", "Update profile", 3, task_service_pb2.FREE),
        # Paid user, very short task (very high priority)
        ("task_5", "Quick validation", 1, task_service_pb2.PAID),
        # Free user, very long task (very low priority)
        ("task_6", "Data analysis", 15, task_service_pb2.FREE),
    ]
    
    print("Adding sample tasks...")
    for task_id, description, processing_time, user_tier in tasks:
        client.add_task(task_id, description, processing_time, user_tier)
        time.sleep(0.1)  # Small delay between tasks
    
    print("\nInitial queue status:")
    client.get_queue_status()
    
    client.close()


def main():
    """Main function for testing."""
    print("Task Distribution System Test Client")
    print("=" * 40)
    
    try:
        # Test connection
        client = TaskClient()
        print("Connected to distributor")
        
        # Create sample tasks
        create_sample_tasks()
        
        # Wait a bit and check status again
        print("\nWaiting 2 seconds...")
        time.sleep(2)
        
        client = TaskClient()
        print("\nUpdated queue status:")
        client.get_queue_status()
        
        client.close()
        
    except grpc.RpcError as e:
        print(f"gRPC Error: {e}")
        print("Make sure the distributor server is running on localhost:50051")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()
