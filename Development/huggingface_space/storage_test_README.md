# Persistent Storage Test for Hugging Face Spaces

This tool helps diagnose issues with persistent storage in Hugging Face Spaces. It's particularly useful when training models or saving data that needs to persist across Space restarts.

## Features

- **Environment Information**: View all Space environment variables and paths
- **Directory Structure Check**: Verify that persistent directories exist and are writable
- **Test File Creation**: Create test files in persistent storage to verify write access
- **Persistence Verification**: Verify that files remain after Space restarts
- **Model Directory Scanner**: Check for saved models and checkpoints

## How to Use

### Option 1: Run from the Combined Interface

1. Launch the combined interface by running:
   ```
   python launch.py
   ```
2. Go to the "Storage Test" tab

### Option 2: Run Standalone

Run the storage test directly with:
```
python persistent_storage_test.py
```

Or launch only the storage test from the launcher:
```
python launch.py --storage-test-only
```

## Testing Process

1. Click **"Get Environment Info"** to view your Space's environment variables
2. Click **"Check Directory Structure"** to verify directories exist and are writable
3. Click **"Create Test Files"** to create sample files in persistent storage
4. Restart your Space using the Settings tab in the Hugging Face interface
5. After restart, run the tool again and click **"Verify Test Files"**
6. If files still exist, persistent storage is working correctly!

## Directory Structure

The tool checks these standard directories:

- **Root**: Base persistent storage directory
- **Trained Model**: Where model checkpoints and weights are saved
- **Tokenized Data**: Location for training data
- **Logs**: Directory for log files
- **Config**: Configuration files directory
- **Test**: Directory for test files

## Troubleshooting

If files disappear after restart:
- Verify you have persistent storage enabled in Space settings
- Check that you're using the correct paths for persistent storage
- Make sure your Space has write permissions for these locations

## Using with Model Training

When training models, make sure to:
1. Save checkpoints frequently
2. Use the persistent storage locations shown in "Environment Info"
3. Enable resume_from_checkpoint in your training configuration