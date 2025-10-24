"""
Agent Service Implementation
Simulates agents that can process tasks assigned by the distributor.
"""
import time
import threading
import grpc
from concurrent import futures

import task_service_pb2
import task_service_pb2_grpc


class AgentService(task_service_pb2_grpc.AgentServicer):
    """Agent Service implementation."""
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.is_processing = False
        self.current_task = None
    
    def ProcessTask(self, request, context):
        """Process a task assigned by the distributor."""
        try:
            print(f"Agent {self.agent_id} received task: {request.id}")
            self.current_task = request
            self.is_processing = True
            
            # Simulate task processing time
            processing_time = request.processing_time
            print(f"Agent {self.agent_id} processing task {request.id} for {processing_time} seconds...")
            
            # Simulate processing
            time.sleep(processing_time)
            
            # Simulate success/failure (90% success rate)
            import random
            success = random.random() < 0.9
            
            result = f"Task {request.id} processed by agent {self.agent_id}"
            if not success:
                result += " (failed)"
            
            self.is_processing = False
            self.current_task = None
            
            print(f"Agent {self.agent_id} completed task {request.id} - Success: {success}")
            
            return task_service_pb2.CompleteTaskRequest(
                agent_id=self.agent_id,
                task_id=request.id,
                success=success,
                result=result
            )
            
        except Exception as e:
            print(f"Agent {self.agent_id} error processing task: {str(e)}")
            self.is_processing = False
            self.current_task = None
            
            return task_service_pb2.CompleteTaskRequest(
                agent_id=self.agent_id,
                task_id=request.id,
                success=False,
                result=f"Error: {str(e)}"
            )


class AgentClient:
    """Client for agents to communicate with the distributor."""
    
    def __init__(self, agent_id: str, distributor_address: str = 'localhost:50051'):
        self.agent_id = agent_id
        self.distributor_address = distributor_address
        self.channel = grpc.insecure_channel(distributor_address)
        self.stub = task_service_pb2_grpc.TaskDistributorStub(self.channel)
        self.running = False
    
    def start_work_loop(self):
        """Start the agent's work loop to continuously request tasks."""
        self.running = True
        print(f"Agent {self.agent_id} starting work loop...")
        
        while self.running:
            try:
                # Request a task from distributor
                request = task_service_pb2.AssignTaskRequest(agent_id=self.agent_id)
                response = self.stub.AssignTask(request)
                
                if response.success:
                    print(f"Agent {self.agent_id} assigned task: {response.task.id}")
                    
                    # Process the task
                    self._process_task(response.task)
                else:
                    print(f"Agent {self.agent_id}: {response.message}")
                    # Wait a bit before requesting again
                    time.sleep(1)
                    
            except grpc.RpcError as e:
                print(f"Agent {self.agent_id} gRPC error: {e}")
                time.sleep(5)  # Wait before retrying
            except Exception as e:
                print(f"Agent {self.agent_id} error: {e}")
                time.sleep(1)
    
    def _process_task(self, task):
        """Process a task and report completion."""
        try:
            print(f"Agent {self.agent_id} processing task {task.id} for {task.processing_time} seconds...")
            
            # Simulate processing time
            time.sleep(task.processing_time)
            
            # Simulate success/failure (90% success rate)
            import random
            success = random.random() < 0.9
            
            result = f"Task {task.id} processed by agent {self.agent_id}"
            if not success:
                result += " (failed)"
            
            # Report completion to distributor
            completion_request = task_service_pb2.CompleteTaskRequest(
                agent_id=self.agent_id,
                task_id=task.id,
                success=success,
                result=result
            )
            
            completion_response = self.stub.CompleteTask(completion_request)
            
            if completion_response.success:
                print(f"Agent {self.agent_id} completed task {task.id} - Success: {success}")
            else:
                print(f"Agent {self.agent_id} failed to report completion: {completion_response.message}")
                
        except Exception as e:
            print(f"Agent {self.agent_id} error processing task {task.id}: {e}")
            
            # Try to report failure
            try:
                completion_request = task_service_pb2.CompleteTaskRequest(
                    agent_id=self.agent_id,
                    task_id=task.id,
                    success=False,
                    result=f"Error: {str(e)}"
                )
                self.stub.CompleteTask(completion_request)
            except:
                pass  # Ignore errors in reporting failure
    
    def stop(self):
        """Stop the agent."""
        self.running = False
        self.channel.close()


def serve_agent(agent_id: str, port: int):
    """Start an agent server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=1))
    task_service_pb2_grpc.add_AgentServicer_to_server(
        AgentService(agent_id), server
    )
    
    listen_addr = f'[::]:{port}'
    server.add_insecure_port(listen_addr)
    
    print(f"Starting Agent {agent_id} server on {listen_addr}")
    server.start()
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print(f"Shutting down Agent {agent_id} server...")
        server.stop(0)


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python agent.py <agent_id> <port>")
        sys.exit(1)
    
    agent_id = sys.argv[1]
    port = int(sys.argv[2])
    
    serve_agent(agent_id, port)
