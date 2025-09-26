#!/bin/bash

# Enhanced Autonomous Agent Installation Script for Kali Linux
# Phase 1 Implementation with Plugin Architecture

echo "🤖 Enhanced Autonomous Agent - Phase 1 Installation"
echo "=================================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then
  echo "❌ Please run as root (sudo ./install_enhanced.sh)"
  exit 1
fi

# Update system
echo "📦 Updating system packages..."
apt-get update -qq

# Install system dependencies for Phase 1 tools
echo "🛠️ Installing Phase 1 tool dependencies..."
apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    nmap \
    nikto \
    sqlmap \
    hashcat \
    john \
    hydra \
    medusa \
    crunch \
    aircrack-ng \
    wifite \
    kismet \
    reaver \
    volatility \
    sleuthkit \
    dirb \
    gobuster \
    whois \
    dnsrecon \
    curl \
    wget \
    git \
    sqlite3

# Install Ollama
echo "🧠 Installing Ollama..."
if ! command -v ollama &> /dev/null; then
    curl -fsSL https://ollama.com/install.sh | sh
    echo "✅ Ollama installed successfully"
else
    echo "✅ Ollama already installed"
fi

# Create Python virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv /opt/enhanced-agent-env
source /opt/enhanced-agent-env/bin/activate

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install ollama requests xmltodict pandas reportlab schedule

# Create directories
echo "📁 Creating directories..."
mkdir -p /opt/enhanced-agent
mkdir -p /var/log/enhanced-agent
mkdir -p /etc/enhanced-agent
mkdir -p /opt/enhanced-agent/plugins

# Copy main script
if [ -f "enhanced_autonomous_agent.py" ]; then
    cp enhanced_autonomous_agent.py /opt/enhanced-agent/
    chmod +x /opt/enhanced-agent/enhanced_autonomous_agent.py
    echo "✅ Main script installed to /opt/enhanced-agent/"
fi

# Create configuration file
cat > /etc/enhanced-agent/config.ini << 'EOF'
[DEFAULT]
debug = false
log_level = INFO
database_path = /var/lib/enhanced-agent/database.db
max_conversation_history = 100
auto_mitre_mapping = true
auto_owasp_mapping = true
parallel_execution = true
max_parallel_jobs = 4

[ollama]
model = llama2
host = localhost
port = 11434

[reporting]
formats = json,html
default_format = json
output_directory = /tmp/agent-reports

[security]
require_confirmation = true
audit_logging = true
risk_threshold = 7.0
EOF

# Create systemd service
cat > /etc/systemd/system/enhanced-agent.service << 'EOF'
[Unit]
Description=Enhanced Autonomous Agent Service
After=network.target ollama.service

[Service]
Type=simple
User=root
WorkingDirectory=/opt/enhanced-agent
Environment=PATH=/opt/enhanced-agent-env/bin
ExecStart=/opt/enhanced-agent-env/bin/python enhanced_autonomous_agent.py --interactive
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Create wrapper script
cat > /usr/local/bin/enhanced-agent << 'EOF'
#!/bin/bash
cd /opt/enhanced-agent
/opt/enhanced-agent-env/bin/python enhanced_autonomous_agent.py "$@"
EOF

chmod +x /usr/local/bin/enhanced-agent

# Setup database directory
mkdir -p /var/lib/enhanced-agent
chown root:root /var/lib/enhanced-agent
chmod 750 /var/lib/enhanced-agent

# Start Ollama service
echo "🧠 Starting Ollama service..."
systemctl enable ollama
systemctl start ollama

# Wait for Ollama to start
echo "⏳ Waiting for Ollama to initialize..."
sleep 10

# Pull default model
echo "📥 Pulling AI model (this may take several minutes)..."
ollama pull llama2

# Create example workflow scripts
cat > /opt/enhanced-agent/example_workflow.py << 'EOF'
#!/usr/bin/env python3
"""
Example workflow using the Enhanced Autonomous Agent
"""

from enhanced_autonomous_agent import EnhancedAutonomousAgent

def reconnaissance_workflow():
    """Example reconnaissance workflow"""
    agent = EnhancedAutonomousAgent(debug=True)

    target = input("Enter target (IP or network): ")

    print(f"🎯 Starting reconnaissance on {target}")

    # Network discovery
    print("\n1. Network Discovery...")
    result1 = agent.execute_plugin_action("network_scanner", "discover", target=target)
    print(f"Status: {'✅' if result1.success else '❌'}")

    # Basic scan
    print("\n2. Basic Network Scan...")
    result2 = agent.execute_plugin_action("network_scanner", "scan", target=target, scan_type="basic")
    print(f"Status: {'✅' if result2.success else '❌'}")

    print("\n🏁 Reconnaissance workflow completed!")

if __name__ == "__main__":
    reconnaissance_workflow()
EOF

chmod +x /opt/enhanced-agent/example_workflow.py

echo ""
echo "🎉 Enhanced Autonomous Agent Installation Complete!"
echo "=================================================="
echo ""
echo "🚀 Usage:"
echo "  enhanced-agent                    # Start interactive mode"
echo "  enhanced-agent --help             # Show help options"
echo "  enhanced-agent --execute network_scanner scan target=127.0.0.1"
echo ""
echo "🔧 Configuration:"
echo "  /etc/enhanced-agent/config.ini"
echo ""
echo "📊 Logs:"
echo "  /var/log/enhanced-agent/agent.log"
echo "  /var/log/enhanced-agent/audit.log"
echo ""
echo "📖 Example:"
echo "  python3 /opt/enhanced-agent/example_workflow.py"
echo ""
echo "🎯 Phase 1 Features Installed:"
echo "  ✅ Plugin-based architecture"
echo "  ✅ Network scanning (nmap)"
echo "  ✅ Password attacks (hashcat, john)"
echo "  ✅ Web application testing (nikto, sqlmap)"
echo "  ✅ Wireless security (aircrack-ng suite)"
echo "  ✅ Digital forensics (volatility, sleuthkit)"
echo "  ✅ MITRE ATT&CK integration"
echo "  ✅ Advanced reporting system"
echo "  ✅ Workflow orchestration"
echo ""
echo "Next: Start with 'enhanced-agent' or explore examples!"
