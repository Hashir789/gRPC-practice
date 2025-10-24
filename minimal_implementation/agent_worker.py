"""
Minimal Agent Worker
Simple agent that requests and processes tasks.
"""
import time
import grpc
import task_service_pb2
import task_service_pb2_grpc


class MinimalAgent:
    """Minimal agent implementation."""
    
    def __init__(self, agent_id, distributor_address='localhost:50051'):
        self.agent_id = agent_id
        self.channel = grpc.insecure_channel(distributor_address)
        self.stub = task_service_pb2_grpc.TaskDistributorStub(self.channel)
        self.running = False
    
    def start_work_loop(self):
        """Start the agent's work loop."""
        self.running = True
        print(f"Agent {self.agent_id} starting...")
        
        while self.running:
            try:
                # Request a task
                request = task_service_pb2.AssignTaskRequest(agent_id=self.agent_id)
                response = self.stub.AssignTask(request)
                
                if response.success:
                    print(f"Agent {self.agent_id} got task: {response.task.id}")
                    self._process_task(response.task)
                else:
                    print(f"Agent {self.agent_id}: {response.message}")
                    time.sleep(1)  # Wait before trying again
                    
            except Exception as e:
                print(f"Agent {self.agent_id} error: {e}")
                time.sleep(1)
    
    def _process_task(self, task):
        """Process a task."""
        try:
            print(f"Agent {self.agent_id} processing {task.id} for {task.processing_time}s...")
            time.sleep(task.processing_time)  # Simulate work
            
            # Report completion
            completion_request = task_service_pb2.CompleteTaskRequest(
                agent_id=self.agent_id,
                task_id=task.id,
                success=True,
                result=f"Completed by {self.agent_id}"
            )
            
            self.stub.CompleteTask(completion_request)
            print(f"Agent {self.agent_id} completed {task.id}")
            
        except Exception as e:
            print(f"Agent {self.agent_id} failed to process {task.id}: {e}")
    
    def stop(self):
        """Stop the agent."""
        self.running = False
        self.channel.close()


def main():
    """Main function."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python agent_worker.py <agent_id>")
        sys.exit(1)
    
    agent_id = sys.argv[1]
    agent = MinimalAgent(agent_id)
    
    try:
        agent.start_work_loop()
    except KeyboardInterrupt:
        print(f"Stopping agent {agent_id}...")
        agent.stop()


if __name__ == '__main__':
    main()
