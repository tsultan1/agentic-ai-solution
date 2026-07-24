# Logging Module
# ==============
# This module handles all logging for the agent.
# Logging lets us see what the agent is doing at each step (for debugging).

"""
Provides shared logging for the ticket-processing workflow.

Logs application progress, LLM steps, successful operations, errors, and
debugging information to the console and a JSON file.
"""

import json
from datetime import datetime
from typing import Any, Dict
from src.config import DEBUG_MODE, LOG_FILE


class Logger:
    """
    Simple logger for the agent.
    Prints to console and optionally saves to a file.
    """
    
    def __init__(self, log_file: str = LOG_FILE):
        """
        Initialize the logger.
        
        Args:
            log_file: Where to save log messages
        """
        self.log_file = log_file
        self.logs = []  # Keep track of all logs in memory
    
    def info(self, message: str, data: Dict[str, Any] = None):
        """
        Log an info message.
        
        Args:
            message: The message to log
            data: Optional dictionary of additional data to log
        """
        # Create a log entry
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": "INFO",
            "message": message,
            "data": data or {}
        }
        
        # Print to console
        print(f"ℹ️  {message}")
        if data and DEBUG_MODE:
            print(f"   Data: {json.dumps(data, indent=2)}")
        
        # Save to logs
        self.logs.append(log_entry)
    
    def debug(self, message: str, data: Dict[str, Any] = None):
        """
        Log a debug message (only shown if DEBUG_MODE is on).
        
        Args:
            message: The message to log
            data: Optional dictionary of additional data to log
        """
        if not DEBUG_MODE:
            return  # Don't log debug messages if debug mode is off
        
        # Create a log entry
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": "DEBUG",
            "message": message,
            "data": data or {}
        }
        
        # Print to console
        print(f"🐛 {message}")
        if data:
            print(f"   Data: {json.dumps(data, indent=2)}")
        
        # Save to logs
        self.logs.append(log_entry)
    
    def step(self, step_name: str, input_data: str = None, output_data: str = None):
        """
        Log an agent step.
        Shows what went into the step and what came out.
        
        Args:
            step_name: Name of the step (e.g., "CLASSIFY")
            input_data: What we sent to the LLM
            output_data: What the LLM returned
        """
        print(f"\n{'='*60}")
        print(f"📋 STEP: {step_name}")
        print(f"{'='*60}")
        
        if input_data:
            print(f"\n📥 Input to LLM:")
            print(f"   {input_data[:200]}...")  # Show first 200 chars
        
        if output_data:
            print(f"\n📤 LLM Response:")
            print(f"   {output_data[:200]}...")  # Show first 200 chars
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": "STEP",
            "step_name": step_name,
            "input": input_data,
            "output": output_data
        }
        self.logs.append(log_entry)
    
    def success(self, message: str):
        """
        Log a success message.
        
        Args:
            message: The success message
        """
        print(f"✅ {message}")
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": "SUCCESS",
            "message": message
        }
        self.logs.append(log_entry)
    
    def error(self, message: str, error: Exception = None):
        """
        Log an error message.
        
        Args:
            message: The error message
            error: The exception object (optional)
        """
        print(f"❌ ERROR: {message}")
        if error:
            print(f"   Details: {str(error)}")
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": "ERROR",
            "message": message,
            "error": str(error) if error else None
        }
        self.logs.append(log_entry)
    
    def save_logs(self):
        """
        Save all logs to a JSON file.
        Useful for later analysis or debugging.
        """
        try:
            with open(self.log_file, 'w') as f:
                json.dump(self.logs, f, indent=2)
            print(f"\n📝 Logs saved to: {self.log_file}")
        except Exception as e:
            print(f"❌ Failed to save logs: {e}")
    
    def print_summary(self):
        """
        Print a summary of all logs.
        """
        print(f"\n{'='*60}")
        print(f"📊 Log Summary")
        print(f"{'='*60}")
        print(f"Total logs: {len(self.logs)}")
        
        # Count by level
        levels = {}
        for log in self.logs:
            level = log.get('level', 'UNKNOWN')
            levels[level] = levels.get(level, 0) + 1
        
        for level, count in levels.items():
            print(f"  {level}: {count}")


# Create a global logger instance
# This is used throughout the codebase
logger = Logger()
