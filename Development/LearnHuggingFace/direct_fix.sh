#!/bin/bash

# Colors for prettier output
RESET="\033[0m"
BOLD="\033[1m"
GREEN="\033[32m"
BLUE="\033[34m"
YELLOW="\033[33m"

echo -e "${BOLD}${BLUE}=== Direct Environment Fix ===${RESET}\n"

# Step 1: Forcibly remove pyenv from PATH
echo -e "${BOLD}Step 1: Removing pyenv from PATH${RESET}"
# Create a clean PATH without pyenv entries
CLEAN_PATH=$(echo $PATH | tr ':' '\n' | grep -v "\.pyenv" | tr '\n' ':')
export PATH="${CLEAN_PATH}:/usr/local/bin:/usr/bin:/bin"
echo -e "  ${GREEN}✓${RESET} Removed pyenv from PATH"

# Step 2: Unset all environment variables related to pyenv and virtualenv
echo -e "\n${BOLD}Step 2: Unsetting environment variables${RESET}"
unset PYENV_VERSION
unset PYENV_VIRTUAL_ENV
unset PYENV_SHELL
unset PYENV_ROOT
unset VIRTUAL_ENV
unset PYENV_VIRTUALENV_INIT
unset PROMPT_COMMAND
echo -e "  ${GREEN}✓${RESET} Unset all pyenv environment variables"

# Step 3: Reset PS1 to remove any environment prefix
echo -e "\n${BOLD}Step 3: Resetting PS1 prompt${RESET}"
# This creates a simple prompt without environment indicators
export PS1="%n@%m %~ %% "
echo -e "  ${GREEN}✓${RESET} Reset PS1 prompt"

# Step 4: Set up conda properly
echo -e "\n${BOLD}Step 4: Setting up conda${RESET}"
if [ -f ~/miniconda3/etc/profile.d/conda.sh ]; then
    source ~/miniconda3/etc/profile.d/conda.sh
    export PATH="/Users/sidak/miniconda3/bin:$PATH"
    echo -e "  ${GREEN}✓${RESET} Sourced conda.sh and added conda to PATH"
else
    echo -e "  ${YELLOW}!${RESET} conda.sh not found at expected location"
fi

# Step 5: Configure conda to not auto-activate base
conda config --set auto_activate_base false
echo -e "  ${GREEN}✓${RESET} Configured conda to not auto-activate base"

# Step 6: Show the result
echo -e "\n${BOLD}Results:${RESET}"
echo -e "  Current PATH first entries:"
echo $PATH | tr ':' '\n' | head -5 | sed 's/^/    /'
echo -e "  Current Python: $(which python 2>/dev/null || echo 'Not found')"

# Step 7: Create instructions for permanent fix
echo -e "\n${BOLD}${BLUE}=== Permanent Fix Instructions ===${RESET}"
cat << 'EOL'
To permanently fix this issue, edit your ~/.zshrc file:

1. Make a backup:
   cp ~/.zshrc ~/.zshrc.backup

2. Edit ~/.zshrc and look for these sections:
   - Remove or comment out the pyenv virtualenv-init line
   - Make sure conda initialization comes BEFORE pyenv initialization

3. For a clean conda setup, use these lines:

   # >>> conda initialize >>>
   if [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
       . "$HOME/miniconda3/etc/profile.d/conda.sh"
   else
       export PATH="$HOME/miniconda3/bin:$PATH"
   fi
   # <<< conda initialize <<<

4. For pyenv WITHOUT auto-activation of virtualenvs:

   # pyenv setup without virtualenv auto-activation
   if command -v pyenv 1>/dev/null 2>&1; then
       export PATH="$HOME/.pyenv/bin:$PATH"
       eval "$(pyenv init --path)"
       eval "$(pyenv init -)"
       # NOTE: The line below is REMOVED to prevent auto-activation
       # eval "$(pyenv virtualenv-init -)"
   fi

5. Apply changes:
   source ~/.zshrc
EOL

echo -e "\n${BOLD}${BLUE}=== Immediate Actions ===${RESET}"
echo -e "1. Try activating your conda environment: ${YELLOW}conda activate hg${RESET}"
echo -e "2. If that works, make the permanent changes described above"
echo -e "\n${BOLD}${GREEN}Script completed!${RESET}"
