# Task Distribution System with gRPC

A distributed task management system with priority-based task assignment using gRPC for communication between a distributor and multiple agents.

## Features

- **Priority Queue**: Tasks are prioritized based on:
  - **User Tier**: Paid users get higher priority than free users
  - **Processing Time**: Shorter tasks get higher priority
  - **Wait Time**: Older tasks move up in priority over time
- **gRPC Communication**: Efficient binary protocol for service communication
- **Concurrent Processing**: Multiple agents can work simultaneously
- **Task Tracking**: Monitor queue status and task assignments

## Architecture

```
┌─────────────────┐    gRPC     ┌─────────────────┐
│   Distributor   │◄──────────►│     Agent 1     │
│  (Priority      │             │   (Worker)      │
│   Queue)        │             └─────────────────┘
└─────────────────┘
         │
         │ gRPC
         ▼
┌─────────────────┐
│     Agent 2     │
│   (Worker)      │
└─────────────────┘
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Start the Distributor Server

```bash
python distributor.py
```

The distributor will start on `localhost:50051` and manage the priority queue.

### 2. Start Agent Workers

In separate terminals, start agent workers:

```bash
# Terminal 2
python agent_worker.py agent1

# Terminal 3  
python agent_worker.py agent2
```

### 3. Add Tasks and Monitor

```bash
python client.py
```

This will add sample tasks and show the queue status.

## Priority Calculation

Tasks are prioritized using a scoring system:

```python
priority_score = base_priority + processing_priority + wait_priority

# Base priority based on user tier
if user_tier == PAID:
    base_priority = 1000
else:  # FREE
    base_priority = 100

# Processing time priority (shorter = higher priority)
processing_priority = max(0, 1000 - processing_time)

# Wait time priority (older = higher priority)
wait_priority = min(wait_time * 10, 500)
```

## Example Task Priorities

| Task | User Tier | Processing Time | Wait Time | Priority Score |
|------|-----------|----------------|-----------|----------------|
| Task A | PAID | 2s | 0s | 1998 |
| Task B | FREE | 2s | 0s | 1098 |
| Task C | PAID | 10s | 0s | 1990 |
| Task D | PAID | 2s | 5s | 2048 |

## API Reference

### Distributor Service

- `AddTask(task)` - Add a new task to the queue
- `AssignTask(agent_id)` - Get the highest priority task for an agent
- `CompleteTask(agent_id, task_id, success, result)` - Mark task as completed
- `GetQueueStatus()` - Get current queue status and pending tasks

### Agent Service

- `ProcessTask(task)` - Process an assigned task

## Files

- `task_service.proto` - gRPC service definitions
- `task_service_pb2.py` - Generated Python protobuf classes
- `task_service_pb2_grpc.py` - Generated Python gRPC classes
- `distributor.py` - Distributor service implementation
- `agent.py` - Agent service implementation
- `agent_worker.py` - Simple agent worker script
- `client.py` - Test client for adding tasks and monitoring
- `requirements.txt` - Python dependencies

## Testing

1. Start the distributor: `python distributor.py`
2. Start two agents: `python agent_worker.py agent1` and `python agent_worker.py agent2`
3. Run the test client: `python client.py`

The system will demonstrate:
- Task prioritization based on user tier, processing time, and wait time
- Concurrent task processing by multiple agents
- Queue status monitoring

## Customization

You can modify the priority calculation in `distributor.py` by adjusting the `_calculate_priority()` method in the `PriorityTask` class.

## Error Handling

The system includes error handling for:
- Network connectivity issues
- Task processing failures
- Invalid task assignments
- Queue management errors

All errors are logged and reported back to clients appropriately.
