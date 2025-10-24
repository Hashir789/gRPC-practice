"""
Agent Worker - A simple agent that requests tasks from the distributor.
"""
import time
import sys
from agent import AgentClient


def main():
    """Main function for agent worker."""
    if len(sys.argv) < 2:
        print("Usage: python agent_worker.py <agent_id> [distributor_address]")
        print("Example: python agent_worker.py agent1")
        print("Example: python agent_worker.py agent2 localhost:50051")
        sys.exit(1)
    
    agent_id = sys.argv[1]
    distributor_address = sys.argv[2] if len(sys.argv) > 2 else 'localhost:50051'
    
    print(f"Starting Agent Worker: {agent_id}")
    print(f"Connecting to distributor at: {distributor_address}")
    
    try:
        # Create and start agent client
        agent = AgentClient(agent_id, distributor_address)
        
        # Start the work loop
        agent.start_work_loop()
        
    except KeyboardInterrupt:
        print(f"\nStopping Agent {agent_id}...")
        agent.stop()
    except Exception as e:
        print(f"Agent {agent_id} error: {e}")


if __name__ == '__main__':
    main()
