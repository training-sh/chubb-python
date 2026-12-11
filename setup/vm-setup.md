## Setup don't use until instructed

```
sudo apt update
```
        

```
sudo apt install -y python3-venv
```

```
sudo apt update
```

```
sudo apt install python3.12 python3.12-venv python3.12-dev
```

```
python3.12 -m venv ~/dataengenv
source ~/dataengenv/bin/activate
```

```
cat <<'EOF' >> ~/.bashrc

# Automatically activate the Data Engineering environment
if [ -f "$HOME/dataengenv/bin/activate" ]; then
    source "$HOME/dataengenv/bin/activate"
fi
EOF

```

```
cat <<'EOF' >> ~/.bashrc

# Disable virtual environment name in prompt
export VIRTUAL_ENV_DISABLE_PROMPT=1

# Show only current directory path
PS1='\w\$ '
EOF
```


```
python -m pip install --upgrade pip
```

```
pip install jupyterlab
```
  
