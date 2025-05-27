#!/usr/bin/env python3
"""
Simple Gradio interface to test if persistent storage is working properly
in your Hugging Face Space.
"""

import os
import gradio as gr
import datetime
import glob
import json
from pathlib import Path

# Configure paths for Hugging Face Spaces
HF_HOME = os.environ.get("HF_HOME", "/home/user")
SPACE_ID = os.environ.get("SPACE_ID", "default")
SPACE_PERSISTENT_DIR = os.path.join(HF_HOME, "spaces", SPACE_ID.split("/")[-1] if "/" in SPACE_ID else SPACE_ID)

# Standard directories
DIRS = {
    "Root": SPACE_PERSISTENT_DIR,
    "Trained Model": os.path.join(SPACE_PERSISTENT_DIR, "trained_model"),
    "Tokenized Data": os.path.join(SPACE_PERSISTENT_DIR, "tokenized_data"),
    "Logs": os.path.join(SPACE_PERSISTENT_DIR, "logs"),
    "Config": os.path.join(SPACE_PERSISTENT_DIR, "config"),
    "Test": os.path.join(SPACE_PERSISTENT_DIR, "test_dir")
}

def get_env_info():
    """Get environment information"""
    env_info = [
        f"Current time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"HF_HOME: {HF_HOME}",
        f"SPACE_ID: {SPACE_ID}",
        f"Persistent directory: {SPACE_PERSISTENT_DIR}",
        "\nEnvironment Variables:"
    ]
    
    # Add relevant environment variables
    for key, value in sorted(os.environ.items()):
        if any(x in key.lower() for x in ["hf", "space", "user", "path", "home"]):
            env_info.append(f"{key}: {value}")
    
    return "\n".join(env_info)

def check_directory_structure():
    """Check if persistent directories exist and are writable"""
    results = ["Directory Status:"]
    
    for name, path in DIRS.items():
        # Check if directory exists
        exists = os.path.exists(path)
        status = "✅ Exists" if exists else "❌ Missing"
        
        # Check if writable
        writable = False
        if exists:
            try:
                test_file = os.path.join(path, ".write_test")
                with open(test_file, 'w') as f:
                    f.write("Test")
                os.remove(test_file)
                writable = True
            except Exception:
                pass
        
        write_status = "✅ Writable" if writable else "❌ Not writable"
        
        # Get directory content count if it exists
        content_count = "N/A"
        if exists:
            try:
                content_count = len(os.listdir(path))
            except Exception:
                content_count = "Error"
        
        results.append(f"{name}: {path}")
        results.append(f"  Status: {status}, {write_status}, Items: {content_count}")
    
    return "\n".join(results)

def create_test_files():
    """Create test files in persistent storage"""
    results = []
    test_dir = DIRS["Test"]
    
    # Create test directory if it doesn't exist
    try:
        os.makedirs(test_dir, exist_ok=True)
        results.append(f"✅ Created test directory: {test_dir}")
    except Exception as e:
        results.append(f"❌ Failed to create test directory: {str(e)}")
        return "\n".join(results)
    
    # Create a text file
    try:
        text_file = os.path.join(test_dir, "test.txt")
        with open(text_file, 'w') as f:
            f.write(f"Test file created at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        results.append(f"✅ Created text file: {text_file}")
    except Exception as e:
        results.append(f"❌ Failed to create text file: {str(e)}")
    
    # Create a JSON file
    try:
        json_file = os.path.join(test_dir, "test.json")
        data = {
            "timestamp": datetime.datetime.now().isoformat(),
            "environment": {
                "space_id": SPACE_ID,
                "hf_home": HF_HOME
            },
            "test_data": [1, 2, 3, 4, 5]
        }
        with open(json_file, 'w') as f:
            json.dump(data, f, indent=2)
        results.append(f"✅ Created JSON file: {json_file}")
    except Exception as e:
        results.append(f"❌ Failed to create JSON file: {str(e)}")
    
    # Create a directory structure
    try:
        nested_dir = os.path.join(test_dir, "nested", "subdirectory")
        os.makedirs(nested_dir, exist_ok=True)
        with open(os.path.join(nested_dir, "nested.txt"), 'w') as f:
            f.write("Nested file")
        results.append(f"✅ Created nested directory structure: {nested_dir}")
    except Exception as e:
        results.append(f"❌ Failed to create nested directory: {str(e)}")
    
    return "\n".join(results)

def verify_test_files():
    """Verify that test files still exist (useful after restart)"""
    results = ["Verifying test files:"]
    test_dir = DIRS["Test"]
    
    if not os.path.exists(test_dir):
        return f"❌ Test directory does not exist: {test_dir}"
    
    # Check for text file
    text_file = os.path.join(test_dir, "test.txt")
    if os.path.exists(text_file):
        try:
            with open(text_file, 'r') as f:
                content = f.read()
            results.append(f"✅ Text file exists: {text_file}")
            results.append(f"   Content: {content}")
        except Exception as e:
            results.append(f"❌ Error reading text file: {str(e)}")
    else:
        results.append(f"❌ Text file missing: {text_file}")
    
    # Check for JSON file
    json_file = os.path.join(test_dir, "test.json")
    if os.path.exists(json_file):
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            results.append(f"✅ JSON file exists: {json_file}")
            results.append(f"   Creation time: {data.get('timestamp', 'unknown')}")
        except Exception as e:
            results.append(f"❌ Error reading JSON file: {str(e)}")
    else:
        results.append(f"❌ JSON file missing: {json_file}")
    
    # Check nested directory
    nested_file = os.path.join(test_dir, "nested", "subdirectory", "nested.txt")
    if os.path.exists(nested_file):
        results.append(f"✅ Nested file exists: {nested_file}")
    else:
        results.append(f"❌ Nested file missing: {nested_file}")
    
    return "\n".join(results)

def scan_model_directory():
    """Scan for model files and checkpoints"""
    results = ["Scanning for model files:"]
    model_dir = DIRS["Trained Model"]
    
    if not os.path.exists(model_dir):
        return f"❌ Model directory does not exist: {model_dir}"
    
    # Check for checkpoint directories
    checkpoint_dirs = glob.glob(os.path.join(model_dir, "checkpoint-*"))
    if checkpoint_dirs:
        results.append(f"Found {len(checkpoint_dirs)} checkpoint directories:")
        for checkpoint in sorted(checkpoint_dirs):
            size = sum(os.path.getsize(os.path.join(dirpath, filename)) 
                      for dirpath, dirnames, filenames in os.walk(checkpoint)
                      for filename in filenames)
            size_str = f"{size / (1024 * 1024):.2f} MB" if size < 1024 * 1024 * 1024 else f"{size / (1024 * 1024 * 1024):.2f} GB"
            results.append(f"  - {os.path.basename(checkpoint)} ({size_str})")
    else:
        results.append("No checkpoint directories found.")
    
    # Check for model files
    model_files = (
        glob.glob(os.path.join(model_dir, "*.bin")) + 
        glob.glob(os.path.join(model_dir, "*.pt")) + 
        glob.glob(os.path.join(model_dir, "*.safetensors")) +
        glob.glob(os.path.join(model_dir, "*.model"))
    )
    
    if model_files:
        results.append(f"Found {len(model_files)} model files:")
        for model_file in sorted(model_files):
            size = os.path.getsize(model_file)
            size_str = f"{size / (1024 * 1024):.2f} MB" if size < 1024 * 1024 * 1024 else f"{size / (1024 * 1024 * 1024):.2f} GB"
            results.append(f"  - {os.path.basename(model_file)} ({size_str})")
    else:
        results.append("No model files found.")
    
    # Check for configuration files
    config_files = (
        glob.glob(os.path.join(model_dir, "config.json")) + 
        glob.glob(os.path.join(model_dir, "*.yaml")) + 
        glob.glob(os.path.join(model_dir, "*.yml"))
    )
    
    if config_files:
        results.append(f"Found {len(config_files)} configuration files:")
        for config_file in sorted(config_files):
            results.append(f"  - {os.path.basename(config_file)}")
    else:
        results.append("No configuration files found.")
    
    return "\n".join(results)

def create_interface():
    """Create Gradio interface"""
    with gr.Blocks(title="Persistent Storage Test") as interface:
        gr.Markdown("# Hugging Face Space Persistent Storage Test")
        gr.Markdown("""
        This tool helps verify if persistent storage is working correctly in your Hugging Face Space.
        It can help diagnose issues with saving models and checkpoints.
        """)
        
        with gr.Tabs():
            with gr.TabItem("Environment Info"):
                env_info_button = gr.Button("Get Environment Info")
                env_info_output = gr.Textbox(label="Environment Information", lines=15)
                
                env_info_button.click(
                    fn=get_env_info,
                    inputs=[],
                    outputs=env_info_output
                )
            
            with gr.TabItem("Directory Structure"):
                check_dirs_button = gr.Button("Check Directory Structure")
                dirs_output = gr.Textbox(label="Directory Status", lines=15)
                
                check_dirs_button.click(
                    fn=check_directory_structure,
                    inputs=[],
                    outputs=dirs_output
                )
            
            with gr.TabItem("Create Test Files"):
                create_files_button = gr.Button("Create Test Files", variant="primary")
                create_files_output = gr.Textbox(label="Creation Results", lines=10)
                
                create_files_button.click(
                    fn=create_test_files,
                    inputs=[],
                    outputs=create_files_output
                )
            
            with gr.TabItem("Verify Persistence"):
                verify_files_button = gr.Button("Verify Test Files")
                verify_output = gr.Textbox(label="Verification Results", lines=10)
                
                verify_files_button.click(
                    fn=verify_test_files,
                    inputs=[],
                    outputs=verify_output
                )
            
            with gr.TabItem("Scan Model Files"):
                scan_model_button = gr.Button("Scan Model Directory")
                scan_output = gr.Textbox(label="Scan Results", lines=15)
                
                scan_model_button.click(
                    fn=scan_model_directory,
                    inputs=[],
                    outputs=scan_output
                )
    
    return interface

if __name__ == "__main__":
    interface = create_interface()
    interface.launch()