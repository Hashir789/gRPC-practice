# Minimal Task Distribution System

A simplified version of the task distribution system with minimal complexity.

## Features

- **Simple Priority**: Only PAID vs FREE user tier priority
- **Basic Queue**: Simple heapq-based priority queue
- **Minimal Code**: ~100 lines total vs ~500+ in full version

## Files

- `distributor.py` - Minimal distributor (80 lines)
- `agent_worker.py` - Minimal agent (70 lines) 
- `client.py` - Minimal test client (60 lines)
- `requirements.txt` - Minimal dependencies

## Usage

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Start distributor:**
```bash
python distributor.py
```

3. **Start agents (in separate terminals):**
```bash
python agent_worker.py agent1
python agent_worker.py agent2
```

4. **Test with client:**
```bash
python client.py
```

## Key Simplifications

- **Priority**: Only user tier (PAID=1, FREE=0)
- **No wait time priority**
- **No processing time priority** 
- **No complex scoring**
- **Minimal error handling**
- **No agent tracking**
- **Simple task processing**

## Comparison

| Feature | Full Version | Minimal Version |
|---------|-------------|-----------------|
| Priority Factors | 3 (tier, time, wait) | 1 (tier only) |
| Code Lines | ~500+ | ~100 |
| Complexity | High | Low |
| Features | Many | Essential only |
