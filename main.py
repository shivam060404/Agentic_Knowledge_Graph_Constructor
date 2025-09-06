#!/usr/bin/env python3
"""
Main entry point for the Agentic Knowledge Graph Constructor.

This script provides a command-line interface for running the knowledge graph
construction pipeline with various options and modes.
"""

import asyncio
import argparse
import sys
from pathlib import Path
from typing import Dict, Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.pipeline.orchestrator import create_orchestrator
from src.config import Config

def print_banner():
    """Print the application banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║              Agentic Knowledge Graph Constructor             ║
    ║                                                              ║
    ║  Build intelligent knowledge graphs from your data using    ║
    ║  AI agents that understand, analyze, and construct.         ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def print_step_separator(step_name: str):
    """Print a visual separator for pipeline steps."""
    print("\n" + "="*60)
    print(f"  {step_name.upper()}")
    print("="*60)

async def run_interactive_mode(orchestrator):
    """Run the application in interactive mode."""
    print("\n🤖 Welcome to Interactive Mode!")
    print("I'll guide you through building your knowledge graph step by step.\n")
    
    # Get initial user input
    print("Let's start by understanding what you want to achieve:")
    user_goal = input("\n💭 What kind of knowledge graph do you want to build? ")
    
    if not user_goal.strip():
        user_goal = "I want to build a knowledge graph from my data files."
        print(f"Using default goal: {user_goal}")
    
    print("\n🚀 Starting the knowledge graph construction pipeline...")
    
    try:
        result = await orchestrator.run_full_pipeline(user_goal)
        
        if result["pipeline_status"] == "completed":
            print("\n✅ Knowledge graph construction completed successfully!")
            print(f"\n📊 Steps completed: {', '.join(result['steps_completed'])}")
        elif result["pipeline_status"] == "error":
            print(f"\n❌ Pipeline failed: {result.get('error', 'Unknown error')}")
        else:
            print(f"\n⚠️  Pipeline status: {result['pipeline_status']}")
            
    except Exception as e:
        print(f"\n❌ Error running pipeline: {str(e)}")

async def run_step_mode(orchestrator, step_name: str, user_input: str):
    """Run a specific step of the pipeline."""
    print(f"\n🎯 Running step: {step_name}")
    
    try:
        result = await orchestrator.run_step(step_name, user_input)
        
        if result.get("status") == "error":
            print(f"❌ Step failed: {result.get('message', 'Unknown error')}")
        else:
            print(f"✅ Step completed successfully")
            if "content" in result:
                print(f"\n📝 Result: {result['content']}")
                
    except Exception as e:
        print(f"❌ Error running step: {str(e)}")

async def run_status_mode(orchestrator):
    """Show the current pipeline status."""
    print("\n📊 Getting pipeline status...")
    
    try:
        status = await orchestrator.get_pipeline_status()
        
        if status["status"] == "success":
            print(f"\n🔄 Current step: {status.get('current_step', 'None')}")
            print(f"📋 Available steps: {', '.join(status['pipeline_steps'])}")
            
            if status.get("agent_states"):
                print("\n🤖 Agent States:")
                for agent_name, state in status["agent_states"].items():
                    if "error" in state:
                        print(f"  ❌ {agent_name}: {state['error']}")
                    else:
                        print(f"  ✅ {agent_name}: Ready")
        else:
            print(f"❌ Failed to get status: {status.get('message', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Error getting status: {str(e)}")

async def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description="Agentic Knowledge Graph Constructor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                                    # Interactive mode
  python main.py --step user_intent "Build a product knowledge graph"
  python main.py --status                          # Show pipeline status
  python main.py --config                          # Show configuration
        """
    )
    
    parser.add_argument(
        "--step",
        choices=["user_intent", "file_suggestion", "schema_proposal", "kg_construction", "unstructured_processing"],
        help="Run a specific pipeline step"
    )
    
    parser.add_argument(
        "--input",
        type=str,
        help="Input message for the step (required when using --step)"
    )
    
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show current pipeline status"
    )
    
    parser.add_argument(
        "--config",
        action="store_true",
        help="Show current configuration"
    )
    
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset the pipeline state"
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Show configuration if requested
    if args.config:
        config = Config()
        print("\n⚙️  Current Configuration:")
        print(f"  Neo4j URI: {config.NEO4J_URI}")
        print(f"  Neo4j Database: {config.NEO4J_DATABASE}")
        print(f"  Model Name: {config.MODEL_NAME}")
        print(f"  Data Directory: {config.DATA_DIR}")
        print(f"  Import Directory: {config.NEO4J_IMPORT_DIR}")
        return
    
    # Initialize orchestrator
    print("\n🔧 Initializing orchestrator...")
    orchestrator = create_orchestrator()
    
    init_result = await orchestrator.initialize()
    if init_result["status"] != "success":
        print(f"❌ Failed to initialize: {init_result['message']}")
        sys.exit(1)
    
    print("✅ Orchestrator initialized successfully")
    
    # Handle different modes
    if args.reset:
        print("\n🔄 Resetting pipeline...")
        reset_result = await orchestrator.reset_pipeline()
        if reset_result["status"] == "success":
            print("✅ Pipeline reset successfully")
        else:
            print(f"❌ Failed to reset: {reset_result['message']}")
    
    elif args.status:
        await run_status_mode(orchestrator)
    
    elif args.step:
        if not args.input:
            print("❌ Error: --input is required when using --step")
            sys.exit(1)
        await run_step_mode(orchestrator, args.step, args.input)
    
    else:
        # Interactive mode
        await run_interactive_mode(orchestrator)
    
    print("\n👋 Thank you for using Agentic Knowledge Graph Constructor!")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        sys.exit(1)