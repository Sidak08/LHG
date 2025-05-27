#!/usr/bin/env python3
"""
Launcher script for Hugging Face Space that combines main app and persistent storage test
"""

import os
import sys
import argparse
import gradio as gr
from pathlib import Path

# Import the main app
script_dir = Path(__file__).parent.absolute()
sys.path.append(str(script_dir))

# Try to import the main app
try:
    import app as main_app
except ImportError:
    print("Warning: Could not import main app. Some functionality may be limited.")
    main_app = None

# Try to import the persistent storage test
try:
    # First try to import it as a module
    try:
        import persistent_storage_test
    except ImportError:
        # If that fails, try to dynamically load it from file
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "persistent_storage_test", 
            os.path.join(script_dir, "persistent_storage_test.py")
        )
        persistent_storage_test = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(persistent_storage_test)
except Exception as e:
    print(f"Warning: Could not import persistent storage test: {e}")
    persistent_storage_test = None

def create_combined_interface():
    """Create a combined interface with tabs for each app"""
    with gr.Blocks(title="Hugging Face Space Tools") as interface:
        with gr.Tabs():
            with gr.TabItem("Main App"):
                if main_app:
                    # Create the main app interface in this tab
                    if hasattr(main_app, 'demo'):
                        # If demo is already created, embed it
                        main_app.demo.render()
                    elif hasattr(main_app, 'create_interface'):
                        # If there's a function to create it, call it
                        main_app.create_interface().render()
                    else:
                        gr.Markdown("# Main App")
                        gr.Markdown("Could not load main app interface.")
                else:
                    gr.Markdown("# Main App")
                    gr.Markdown("Main app module not available.")
            
            with gr.TabItem("Storage Test"):
                if persistent_storage_test:
                    # Create the storage test interface in this tab
                    if hasattr(persistent_storage_test, 'create_interface'):
                        persistent_storage_test.create_interface().render()
                    else:
                        gr.Markdown("# Storage Test")
                        gr.Markdown("Storage test interface could not be loaded.")
                else:
                    gr.Markdown("# Storage Test")
                    gr.Markdown("Storage test module not available.")
    
    return interface

def main():
    parser = argparse.ArgumentParser(description="Launch Hugging Face Space tools")
    parser.add_argument("--storage-test-only", action="store_true", 
                        help="Launch only the persistent storage test")
    parser.add_argument("--main-app-only", action="store_true",
                        help="Launch only the main app")
    args = parser.parse_args()
    
    if args.storage_test_only and persistent_storage_test:
        # Launch only the storage test
        if hasattr(persistent_storage_test, 'create_interface'):
            interface = persistent_storage_test.create_interface()
            interface.launch()
        else:
            print("Error: Storage test has no create_interface function")
            return 1
    elif args.main_app_only and main_app:
        # Launch only the main app
        if hasattr(main_app, 'demo'):
            main_app.demo.launch()
        elif hasattr(main_app, 'create_interface'):
            interface = main_app.create_interface()
            interface.launch()
        else:
            print("Error: Main app has no demo or create_interface")
            return 1
    else:
        # Launch combined interface
        interface = create_combined_interface()
        interface.launch()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())